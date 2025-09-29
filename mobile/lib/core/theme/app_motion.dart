import 'package:flutter/widgets.dart';

abstract final class AppMotion {
  static const Duration pulse = Duration(milliseconds: 600);
  static const Duration statusChange = Duration(milliseconds: 350);
  static const Duration pageEnter = Duration(milliseconds: 420);
  static const Duration transition = Duration(milliseconds: 280);
  static const Duration press = Duration(milliseconds: 160);
  static const Duration staggerStep = Duration(milliseconds: 36);

  static const Curve enter = Cubic(0.22, 1, 0.36, 1);
  static const Curve exit = Cubic(0.4, 0, 1, 1);
  static const Curve pulseCurve = Curves.easeOutCubic;
  static const Curve statusCurve = Curves.easeInOut;

  static const int staggerCap = 6;
  static const double pageSlide = 0.02;
  static const double itemSlide = 0.1;

  static bool reduceMotionOf(BuildContext context) {
    return MediaQuery.disableAnimationsOf(context);
  }
}
