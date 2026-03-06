const BASE = '/api';

async function request(method, path, body) {
  const opts = { method, headers: {} };
  if (body) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(`${BASE}${path}`, opts);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || res.statusText);
  }
  return res.json();
}

export const api = {
  listTasks: () => request('GET', '/tasks'),
  createTask: (name) => request('POST', '/tasks', { name }),
  getTask: (id) => request('GET', `/tasks/${id}`),
  deleteTask: (id) => request('DELETE', `/tasks/${id}`),
  startTask: (id, data) => request('POST', `/tasks/${id}/start`, data),
  completeTask: (id) => request('POST', `/tasks/${id}/complete`),
  requestScreenshot: (id, url) => request('POST', `/tasks/${id}/screenshot`, { url }),
  screenshotStatus: (id) => request('GET', `/tasks/${id}/screenshot/status`),
  addAnnotation: (id, data) => request('POST', `/tasks/${id}/annotations`, data),
};
