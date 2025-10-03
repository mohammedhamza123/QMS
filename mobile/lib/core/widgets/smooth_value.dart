import 'package:flutter/material.dart';

import '../theme/app_motion.dart';

class SmoothValue extends StatelessWidget {
  const SmoothValue({
    super.key,
    required this.value,
    this.style,
    this.reduceMotion = false,
  });

  static const double _rise = 0.4;

  final String value;
  final TextStyle? style;
  final bool reduceMotion;

  @override
  Widget build(BuildContext context) {
    return ClipRect(
      child: AnimatedSwitcher(
        duration: reduceMotion ? Duration.zero : AppMotion.statusChange,
        switchInCurve: AppMotion.enter,
        switchOutCurve: AppMotion.exit,
        transitionBuilder: _riseFade,
        child: Text(value, key: ValueKey<String>(value), style: style),
      ),
    );
  }

  static Widget _riseFade(Widget child, Animation<double> animation) {
    return FadeTransition(
      opacity: animation,
      child: SlideTransition(
        position: Tween<Offset>(
          begin: const Offset(0, _rise),
          end: Offset.zero,
        ).animate(animation),
        child: child,
      ),
    );
  }
}
