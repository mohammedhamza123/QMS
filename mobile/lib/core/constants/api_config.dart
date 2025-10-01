import 'package:flutter/foundation.dart';

/// يحدّد عنوان الخادم حسب المنصة.
///
/// - Windows/macOS/Linux/الويب: `127.0.0.1` (نفس الجهاز)
/// - Android و iOS: عنوان الجهاز المضيف على الشبكة المحلية حتى يعمل الهاتف الحقيقي
///
/// غيّر العنوان عند تغيّر الـ IP:
/// `flutter run --dart-define=API_HOST=172.20.10.2`
/// أو العنوان كاملاً: `--dart-define=API_BASE_URL=http://172.20.10.2:8000`
abstract final class ApiConfig {
  static const int serverPort = 8000;
  static const String _loopbackHost = '127.0.0.1';

  /// عنوان هذا الحاسوب على شبكة الواي فاي (Wi-Fi).
  static const String _lanHost = String.fromEnvironment(
    'API_HOST',
    defaultValue: '172.20.10.2',
  );
  static const String _envBaseUrl = String.fromEnvironment('API_BASE_URL');

  static String get baseUrl {
    if (_envBaseUrl.isNotEmpty) {
      return _envBaseUrl;
    }
    final String host = _runsOnSameMachine ? _loopbackHost : _lanHost;
    return 'http://$host:$serverPort';
  }

  static bool get _runsOnSameMachine {
    if (kIsWeb) {
      return true;
    }
    return defaultTargetPlatform == TargetPlatform.windows ||
        defaultTargetPlatform == TargetPlatform.linux ||
        defaultTargetPlatform == TargetPlatform.macOS;
  }

  static String? resolveMediaUrl(String? value) {
    if (value == null || value.isEmpty) return null;
    if (value.startsWith('http://') || value.startsWith('https://')) {
      return value;
    }
    if (value.startsWith('/')) return '$baseUrl$value';
    return null;
  }

  static String get wsBaseUrl {
    if (baseUrl.startsWith('https://')) {
      return baseUrl.replaceFirst('https://', 'wss://');
    }
    return baseUrl.replaceFirst('http://', 'ws://');
  }
}
