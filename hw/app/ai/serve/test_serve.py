"""CPU-only tests; minimal import stubs are used when optional packages are absent."""
import asyncio
import importlib.util
import sys
import types
import unittest
from types import SimpleNamespace
from unittest.mock import patch

try:
    import fastapi  # noqa: F401
except ImportError:
    fastapi = types.ModuleType('fastapi')
    class FastAPI:
        def __init__(self, **kwargs): self.state = SimpleNamespace()
        def get(self, *args, **kwargs): return lambda fn: fn
        post = get
    fastapi.FastAPI, fastapi.Request = FastAPI, object
    responses = types.ModuleType('fastapi.responses')
    class JSONResponse:
        def __init__(self, content, status_code): self.content, self.status_code = content, status_code
    responses.JSONResponse = JSONResponse
    sys.modules.update({'fastapi': fastapi, 'fastapi.responses': responses})
try:
    import PIL  # noqa: F401
except ImportError:
    pil = types.ModuleType('PIL')
    pil.Image = SimpleNamespace()
    pil.ImageOps = SimpleNamespace()
    pil.UnidentifiedImageError = type('UnidentifiedImageError', (OSError,), {})
    sys.modules['PIL'] = pil
import serve

class Value:
    def __init__(self, value): self.value = value
    def item(self): return self.value
class Box:
    def __init__(self, cls, confidence):
        self.cls, self.conf = Value(cls), Value(confidence)
        self.xyxy = [SimpleNamespace(tolist=lambda: [1.1, 2.2, 3.3, 4.4])]

def settings(**kwargs):
    data = dict(model_kind='trained', weights='unused', tag='hw-12a-xxxxxx', api_key='test-key', conf_threshold=.25, imgsz=640, nms_iou=.7, max_batch=32, batch_wait_ms=25, port=8101)
    data.update(kwargs)
    return serve.Settings(**data)

class ServeTests(unittest.IsolatedAsyncioTestCase):
    def test_serialization(self):
        result = SimpleNamespace(boxes=[Box(0, .25), Box(1, .12), Box(2, .099), Box(9, .9)])
        self.assertEqual(serve.serialize_result(result, 'trained'), [dict(cls='car', conf=.25, xyxy=[1,2,3,4]), dict(cls='bus', conf=.12, xyxy=[1,2,3,4])])
        self.assertEqual(serve.serialize_result(SimpleNamespace(boxes=[Box(2,.5), Box(5,.4), Box(7,.3)]), 'baseline')[2]['cls'], 'truck')

    async def test_batch_and_prediction_options(self):
        class Model:
            def predict(self, **kwargs):
                self.kwargs = kwargs
                return [SimpleNamespace(boxes=[Box(0,.2)]) for _ in kwargs['source']]
        model = Model(); worker = serve.BatchWorker(model, settings()); worker.start()
        try:
            results = await asyncio.gather(*(worker.submit(i) for i in range(3)))
            self.assertEqual(len(model.kwargs['source']), 3)
            self.assertEqual((model.kwargs['conf'], model.kwargs['max_det'], model.kwargs['half'], model.kwargs['agnostic_nms']), (.1, 300, False, False))
            self.assertEqual([r[0]['cls'] for r in results], ['car'] * 3)
        finally: await worker.close()

    async def test_authentication(self):
        request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=settings(), worker=object())), headers={})
        result = await serve.predict(request)
        self.assertEqual(result.status_code, 401)
        request.headers = {'authorization': 'Bearer wrong'}
        self.assertEqual((await serve.predict(request)).status_code, 401)

    def test_settings_validation(self):
        with patch.dict('os.environ', {'MODEL_KIND': 'invalid'}, clear=True):
            with self.assertRaises(ValueError): serve.Settings.from_env()

if __name__ == '__main__': unittest.main()
