export function filterResults(items, status) {
  return status === 'ALL' ? items : items.filter(item => item.status === status);
}
