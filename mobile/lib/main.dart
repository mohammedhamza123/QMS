import 'package:flutter/material.dart';

import 'app.dart';
import 'core/di/injection.dart';
import 'features/notifications/data/push_notification_service.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await configureDependencies();
  await sl<PushNotificationService>().initialize();
  runApp(QmsApp());
}
