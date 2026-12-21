"""RoadCount inference worker. Run one uvicorn process per GPU slot.

Configure MODEL_KIND=baseline|trained, WEIGHTS, STUDENT_TAG, AI_API_KEY,
CONF_THRESHOLD, IMGSZ, NMS_IOU, MAX_BATCH and BATCH_WAIT_MS in the process
environment. Set CUDA_VISIBLE_DEVICES before starting each worker.
"""
from __future__ import annotations

import asyncio
import hmac
import io
import os
from contextlib import asynccontextmanager
from dataclasses import dataclass

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from PIL import Image, ImageOps, UnidentifiedImageError


@dataclass(frozen=True)
class Settings:
    model_kind: str
    weights: str
    tag: str
    api_key: str
    conf_threshold: float
    imgsz: int
    nms_iou: float
    max_batch: int
    batch_wait_ms: float
    port: int

    @classmethod
    def from_env(cls):
        kind = os.getenv("MODEL_KIND", "trained")
        if kind not in ("baseline", "trained"):
            raise ValueError("MODEL_KIND must be baseline or trained")
        threshold = float(os.getenv("CONF_THRESHOLD", "0.25"))
        imgsz = int(os.getenv("IMGSZ", "640"))
        iou = float(os.getenv("NMS_IOU", "0.7"))
        batch = int(os.getenv("MAX_BATCH", "32"))
        wait = float(os.getenv("BATCH_WAIT_MS", "5"))
        port = int(os.getenv("PORT", "8101"))
        if not 0.10 <= threshold <= 0.90 or imgsz <= 0 or not 0 < iou <= 1 or batch < 1 or wait < 0 or not 1 <= port <= 65535:
            raise ValueError("Invalid inference settings")
        return cls(kind, os.getenv("WEIGHTS", "yolo11s.pt" if kind == "baseline" else "best.pt"),
                   os.getenv("STUDENT_TAG", "hw-12a-xxxxxx"), os.getenv("AI_API_KEY", ""),
                   threshold, imgsz, iou, batch, wait, port)


def serialize_result(result, kind):
    """Convert YOLO detections to the shared original-pixel box contract."""
    class_map = {2: "car", 5: "bus", 7: "truck"} if kind == "baseline" else {0: "car", 1: "bus", 2: "truck"}
    boxes = []
    for box in result.boxes:
        cls = class_map.get(int(box.cls.item()))
        confidence = float(box.conf.item())
        if cls is not None and confidence >= 0.10:
            boxes.append({"cls": cls, "conf": round(confidence, 4),
                          "xyxy": [int(round(float(x))) for x in box.xyxy[0].tolist()]})
    return boxes


class BatchWorker:
    def __init__(self, model, settings):
        self.model = model
        self.settings = settings
        self.queue = asyncio.Queue()
        self.task = None

    def start(self):
        self.task = asyncio.create_task(self._run())

    async def close(self):
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        while not self.queue.empty():
            _, future = self.queue.get_nowait()
            if not future.done():
                future.set_exception(RuntimeError("Worker stopped"))

    async def submit(self, image):
        future = asyncio.get_running_loop().create_future()
        await self.queue.put((image, future))
        return await future

    def _infer(self, images):
        return list(self.model.predict(source=images, conf=0.10, imgsz=self.settings.imgsz,
                                       iou=self.settings.nms_iou, max_det=300, half=False,
                                       agnostic_nms=False, verbose=False))

    async def _run(self):
        while True:
            batch = [await self.queue.get()]
            deadline = asyncio.get_running_loop().time() + self.settings.batch_wait_ms / 1000
            try:
                while len(batch) < self.settings.max_batch:
                    remaining = deadline - asyncio.get_running_loop().time()
                    if remaining <= 0:
                        break
                    try:
                        batch.append(await asyncio.wait_for(self.queue.get(), remaining))
                    except asyncio.TimeoutError:
                        break
                active = [(image, future) for image, future in batch if not future.cancelled()]
                if not active:
                    continue
                results = await asyncio.to_thread(self._infer, [image for image, _ in active])
                if len(results) != len(active):
                    raise RuntimeError("Model returned an unexpected result count")
                for (_, future), result in zip(active, results):
                    if not future.done():
                        future.set_result(serialize_result(result, self.settings.model_kind))
            except asyncio.CancelledError:
                for _, future in batch:
                    if not future.done():
                        future.cancel()
                raise
            except Exception as exc:
                for _, future in batch:
                    if not future.done():
                        future.set_exception(exc)


@asynccontextmanager
async def lifespan(app):
    settings = Settings.from_env()
    # Imported only on worker startup so the module can be inspected on CPU.
    from ultralytics import YOLO
    model = await asyncio.to_thread(YOLO, settings.weights)
    worker = BatchWorker(model, settings)
    app.state.settings = settings
    app.state.worker = worker
    worker.start()
    try:
        yield
    finally:
        await worker.close()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
async def health(request: Request):
    settings = getattr(request.app.state, "settings", None)
    if settings is None:
        return JSONResponse({"error": "not_ready"}, status_code=503)
    return {"status": "ok", "model": settings.model_kind, "port": settings.port}


@app.post("/predict")
async def predict(request: Request):
    settings = getattr(request.app.state, "settings", None)
    worker = getattr(request.app.state, "worker", None)
    if settings is None or worker is None:
        return JSONResponse({"error": "not_ready"}, status_code=503)
    if settings.api_key and not hmac.compare_digest(
        request.headers.get("authorization", "").encode(), ("Bearer " + settings.api_key).encode()
    ):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    try:
        form = await request.form()
        file = form.get("file")
        if file is None or not hasattr(file, "read"):
            return JSONResponse({"error": "no_file"}, status_code=400)
        data = await file.read()
        with Image.open(io.BytesIO(data)) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        return JSONResponse({"error": "invalid_image"}, status_code=400)
    try:
        boxes = await worker.submit(image)
    except Exception:
        return JSONResponse({"error": "inference_failed"}, status_code=500)
    return {"tag": settings.tag, "model": settings.model_kind,
            "raw": {"boxes": boxes, "conf_threshold": settings.conf_threshold, "imgsz": settings.imgsz}}
