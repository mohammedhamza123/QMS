import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/foundation.dart';

/// إعدادات مشروع Firebase لتطبيق أندرويد `com.qms.qms`.
abstract final class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform {
    if (defaultTargetPlatform == TargetPlatform.android) {
      return android;
    }
    throw UnsupportedError('إشعارات Firebase مهيّأة لأندرويد فقط.');
  }

  static const FirebaseOptions android = FirebaseOptions(
    apiKey: 'AIzaSyAJdDT3Mwzj3NcoTnoGFwD74BZM3zpQNtU',
    appId: '1:392176149385:android:d94d6231ff86b091987758',
    messagingSenderId: '392176149385',
    projectId: 'qmsq-71d6f',
    storageBucket: 'qmsq-71d6f.firebasestorage.app',
  );
}
