import 'package:flutter/material.dart';

import 'app_motion.dart';

const double _coveredScale = 0.985;

Widget qmsFadeSlideTransition(
  BuildContext context,
  Animation<double> animation,
  Animation<double> secondaryAnimation,
  Widget child,
) {
  if (AppMotion.reduceMotionOf(context)) return child;

  final fade = CurveTween(
    curve: const Interval(0, 0.7, curve: AppMotion.enter),
  ).animate(animation);
  final slide = Tween<Offset>(
    begin: const Offset(0, AppMotion.pageSlide),
    end: Offset.zero,
  ).chain(CurveTween(curve: AppMotion.enter)).animate(animation);
  final scale = Tween<double>(
    begin: 1,
    end: _coveredScale,
  ).chain(CurveTween(curve: AppMotion.exit)).animate(secondaryAnimation);

  return ScaleTransition(
    scale: scale,
    child: FadeTransition(
      opacity: fade,
      child: SlideTransition(position: slide, child: child),
    ),
  );
}

class QmsPageTransitionsBuilder extends PageTransitionsBuilder {
  const QmsPageTransitionsBuilder();

  @override
  Widget buildTransitions<T>(
    PageRoute<T> route,
    BuildContext context,
    Animation<double> animation,
    Animation<double> secondaryAnimation,
    Widget child,
  ) {
    return qmsFadeSlideTransition(
      context,
      animation,
      secondaryAnimation,
      child,
    );
  }
}
