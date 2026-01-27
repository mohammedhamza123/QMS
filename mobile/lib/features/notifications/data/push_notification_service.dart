import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../../../core/error/exceptions.dart';
import '../../../core/firebase/firebase_options.dart';
import '../../../core/storage/storage_keys.dart';
import 'datasources/notifications_remote_datasource.dart';

const _turnsChannelId = 'qms_turns';
const _updatesChannelId = 'qms_updates';
const _turnsChannelName = 'دورّك في الطابور';
const _updatesChannelName = 'تحديثات الطابور';

@pragma('vm:entry-point')
Future<void> firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
}

class PushNotificationService {
  PushNotificationService({
    required NotificationsRemoteDataSource remote,
    required FlutterSecureStorage secureStorage,
  }) : _remote = remote,
       _secureStorage = secureStorage;

  final NotificationsRemoteDataSource _remote;
  final FlutterSecureStorage _secureStorage;
  final FlutterLocalNotificationsPlugin _local =
      FlutterLocalNotificationsPlugin();

  bool _ready = false;

  bool get _supportsPush =>
      !kIsWeb && defaultTargetPlatform == TargetPlatform.android;

  Future<void> initialize() async {
    if (!_supportsPush) {
      return;
    }
    await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
    FirebaseMessaging.onBackgroundMessage(firebaseMessagingBackgroundHandler);
    await _local.initialize(
      settings: const InitializationSettings(
        android: AndroidInitializationSettings('@drawable/ic_notification'),
      ),
    );
    await _createChannels();
    await _requestPermission();
    FirebaseMessaging.onMessage.listen(_showForeground);
    // onTokenRefresh يعيد رمز FCM الذي يقبله إرسال HTTP v1، لا معرّف التثبيت.
    // ignore: deprecated_member_use
    FirebaseMessaging.instance.onTokenRefresh.listen(syncToken);
    _ready = true;
  }

  Future<void> syncToken([String? refreshedToken]) async {
    if (!_ready) {
      return;
    }
    // ignore: deprecated_member_use
    final token = refreshedToken ?? await FirebaseMessaging.instance.getToken();
    if (token == null || token.isEmpty) {
      return;
    }
    await _secureStorage.write(key: StorageKeys.fcmToken, value: token);
    try {
      await _remote.registerDevice(fcmToken: token, platform: 'android');
    } on ServerException {
      // يُعاد الربط عند الدخول التالي إذا رفض الخادم الطلب مؤقتاً.
    } on NetworkException {
      // الجهاز قد يكون دون اتصال عند فتح التطبيق.
    }
  }

  Future<void> _createChannels() async {
    final android = _local
        .resolvePlatformSpecificImplementation<
          AndroidFlutterLocalNotificationsPlugin
        >();
    if (android == null) {
      return;
    }
    await android.createNotificationChannel(
      const AndroidNotificationChannel(
        _turnsChannelId,
        _turnsChannelName,
        description: 'تنبيه عند حلول دورك أو عندما تصبح التالي',
        importance: Importance.max,
      ),
    );
    await android.createNotificationChannel(
      const AndroidNotificationChannel(
        _updatesChannelId,
        _updatesChannelName,
        description: 'حجز الدور والتأخير والإعلانات وحالة الخدمة',
        importance: Importance.high,
      ),
    );
  }

  Future<void> _requestPermission() async {
    await FirebaseMessaging.instance.requestPermission(
      alert: true,
      badge: true,
      sound: true,
    );
    final android = _local
        .resolvePlatformSpecificImplementation<
          AndroidFlutterLocalNotificationsPlugin
        >();
    await android?.requestNotificationsPermission();
  }

  Future<void> _showForeground(RemoteMessage message) async {
    final notification = message.notification;
    if (notification == null) {
      return;
    }
    final urgent = message.data['urgent'] == '1';
    await _local.show(
      id: DateTime.now().millisecondsSinceEpoch.remainder(100000),
      title: notification.title,
      body: notification.body,
      notificationDetails: NotificationDetails(
        android: AndroidNotificationDetails(
          urgent ? _turnsChannelId : _updatesChannelId,
          urgent ? _turnsChannelName : _updatesChannelName,
          importance: urgent ? Importance.max : Importance.high,
          priority: urgent ? Priority.max : Priority.high,
          icon: 'ic_notification',
        ),
      ),
    );
  }
}
