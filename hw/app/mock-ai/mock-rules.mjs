export function mockParse(filename) {
  const name = String(filename).split(/[\\/]/).pop().toLowerCase();
  const m = name.match(/(?:^|[^a-z0-9])c(\d{1,3})_b(\d{1,3})_t(\d{1,3})(?!\d)/i);
  const [car,bus,truck] = m ? m.slice(1).map(Number) : [5,0,0];
  return {car,bus,truck,poison:name.includes('poison'),fail2:name.includes('fail2')};
}
export function mockHttpStatus(filename, attempt) {
  const p = mockParse(filename);
  return p.poison || (p.fail2 && attempt <= 2) ? 500 : 200;
}
export const mock_parse = mockParse;
export const mock_http_status = mockHttpStatus;
