/// API Configuration - Centralized settings for all API calls
///
/// Change only [host] below when your PC's IP address changes.
///   - Android emulator: 10.0.2.2
///   - Physical phone on the same Wi-Fi as the PC: your PC's IPv4 (run `ipconfig`)

class ApiConfig {
  /// >>> CHANGE ONLY THIS LINE <<<
  static const String host = '10.0.2.2';

  /// Health_Research_ML_Models (Port 8000) - authentication, dashboard, sessions
  static const String baseUrl = 'http://$host:8000';

  /// OnDeviceSummarization / Overstimulated (Port 8001)
  static const String baseUrl1 = 'http://$host:8001';

  /// ResearchBurnout (Port 8002)
  static const String baseUrl2 = 'http://$host:8002';

  /// Time series prediction (Port 8003) - stress, depression, anxiety predictions
  static const String baseUrl3 = 'http://$host:8003';

  /// Agora Token Server URL (Port 8000) - for video call tokens
  static const String agoraTokenServerUrl = 'http://$host:8000';

  /// API Version (optional, for future use)
  static const String apiVersion = '/api';

  // ──────────────────────────────────────────────────────────────
  // Authentication Endpoints
  // ──────────────────────────────────────────────────────────────

  static const String loginEndpoint = '$apiVersion/patients/login';
  static String get loginUrl => '$baseUrl$loginEndpoint';

  static const String registerEndpoint = '$apiVersion/patients/register';
  static String get registerUrl => '$baseUrl$registerEndpoint';

  // ──────────────────────────────────────────────────────────────
  // Session Endpoints
  // ──────────────────────────────────────────────────────────────

  static const String sessionsEndpoint = '$apiVersion/sessions';
  static String get sessionsUrl => '$baseUrl$sessionsEndpoint';

  static const String doctorsAvailableEndpoint =
      '$apiVersion/sessions/doctors/available';
  static String get doctorsAvailableUrl => '$baseUrl$doctorsAvailableEndpoint';

  static const String sessionCreateEndpoint =
      '$apiVersion/sessions/SessionCreate';
  static String get sessionCreateUrl => '$baseUrl$sessionCreateEndpoint';

  // ──────────────────────────────────────────────────────────────
  // Dashboard Endpoints
  // ──────────────────────────────────────────────────────────────

  static const String dashboardEndpoint = '$apiVersion/patients/dashboard';
  static String get dashboardUrl => '$baseUrl$dashboardEndpoint';

  // ──────────────────────────────────────────────────────────────
  // HTTP Headers
  // ──────────────────────────────────────────────────────────────

  static const Map<String, String> defaultHeaders = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  };

  // ──────────────────────────────────────────────────────────────
  // Timeouts (in seconds)
  // ──────────────────────────────────────────────────────────────

  static const int connectionTimeout = 30;
  static const int receiveTimeout = 30;

  // ──────────────────────────────────────────────────────────────
  // Environment Configuration
  // ──────────────────────────────────────────────────────────────

  /// Get current environment
  static String getEnvironment() {
    if (baseUrl.contains('localhost') ||
        baseUrl.contains('127.0.0.1') ||
        baseUrl.contains('10.0.2.2') ||
        baseUrl.contains('192.168.') ||
        baseUrl.contains('10.33')) {
      return 'Development';
    } else if (baseUrl.contains('staging')) {
      return 'Staging';
    } else {
      return 'Production';
    }
  }

  /// Get base URL with optional suffix
  static String buildUrl(String endpoint) {
    if (endpoint.startsWith('/')) {
      return '$baseUrl$endpoint';
    }
    return '$baseUrl/$endpoint';
  }

  /// Print current configuration (useful for debugging)
  static void printConfig() {
    print('╔════════════════════════════════════════════════════╗');
    print('║        API CONFIGURATION                           ║');
    print('╠════════════════════════════════════════════════════╣');
    print('║ Environment: ${getEnvironment().padRight(38)}║');
    print('║ Base URL: ${baseUrl.padRight(41)}║');
    print('║ API Version: ${apiVersion.padRight(39)}║');
    print('║ Connection Timeout: ${connectionTimeout}s${' ' * 27}║');
    print('║ Receive Timeout: ${receiveTimeout}s${' ' * 29}║');
    print('╚════════════════════════════════════════════════════╝');
  }
}

/// Quick reference for all available endpoints
class ApiEndpoints {
  // Authentication
  static const String LOGIN = ApiConfig.loginEndpoint;
  static const String REGISTER = ApiConfig.registerEndpoint;

  // Sessions
  static const String SESSIONS = ApiConfig.sessionsEndpoint;
  static const String DOCTORS_AVAILABLE = ApiConfig.doctorsAvailableEndpoint;
  static const String SESSION_CREATE = ApiConfig.sessionCreateEndpoint;

  // Dashboard
  static const String DASHBOARD = ApiConfig.dashboardEndpoint;
}