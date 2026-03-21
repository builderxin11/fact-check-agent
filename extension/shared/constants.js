const CONFIG = {
  // Default fallback; override via extension popup settings
  API_BASE_URL: "http://localhost:8000",
  API_VERIFY_ENDPOINT: "/api/v1/verify",
  API_HEALTH_ENDPOINT: "/api/v1/health",
};

const STATUS = {
  SUPPORTED: "Supported",
  REFUTED: "Refuted",
  UNVERIFIED: "Unverified",
};

const MESSAGES = {
  VERIFY_TEXT: "verify_text",
  VERIFICATION_RESULT: "verification_result",
  VERIFICATION_ERROR: "verification_error",
};
