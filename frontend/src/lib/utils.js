const STATUS_LABELS = { new: 'New', in_progress: 'In Progress', completed: 'Completed' };
const STATUS_CLASSES = { new: 'status-new', in_progress: 'status-progress', completed: 'status-done' };

export function statusLabel(status) {
  return STATUS_LABELS[status] || status;
}

export function statusClass(status) {
  return STATUS_CLASSES[status] || '';
}
