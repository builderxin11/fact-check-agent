const CONFIG = {
  // Default fallback; override via extension popup settings
  API_BASE_URL: "https://z02bt5saib.execute-api.us-east-1.amazonaws.com",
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
