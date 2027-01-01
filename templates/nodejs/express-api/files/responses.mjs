export class ApiError extends Error {
  constructor(status, message, errors = {}) {
    super(message);
    this.status = status;
    this.errors = errors;
  }
}

export function success(message, data, pagination) {
  return { success: true, message, data, pagination };
}
