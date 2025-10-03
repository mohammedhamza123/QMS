import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';

/// العنصر البصري المميّز: شريط نبض يعبّر عن ازدحام الطابور أو انتقال الدور.
class MeridianPulse extends StatefulWidget {
  const MeridianPulse({
    super.key,
    required this.progress,
    this.height = 4,
    this.trackColor,
    this.fillColor,
    this.animate = true,
    this.showGlow = false,
  });

  /// من 0.0 (هادئ) إلى 1.0 (مزدحم).
  final double progress;
  final double height;
  final Color? trackColor;
  final Color? fillColor;
  final bool animate;
  final bool showGlow;

  @override
  State<MeridianPulse> createState() => _MeridianPulseState();
}

class _MeridianPulseState extends State<MeridianPulse>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _glowAnimation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(vsync: this, duration: AppMotion.pulse);
    _glowAnimation = Tween<double>(begin: 0.3, end: 1).animate(
      CurvedAnimation(parent: _controller, curve: AppMotion.pulseCurve),
    );
    if (widget.showGlow) {
      _controller.repeat(reverse: true);
    }
  }

  @override
  void didUpdateWidget(MeridianPulse oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.showGlow && !_controller.isAnimating) {
      _controller.repeat(reverse: true);
    } else if (!widget.showGlow) {
      _controller.stop();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Color _fillColorForProgress(double value) {
    if (value < 0.35) return AppColors.oliveSignal;
    if (value < 0.7) return AppColors.amberQueue;
    return AppColors.copperGate;
  }

  @override
  Widget build(BuildContext context) {
    final clampedProgress = widget.progress.clamp(0.0, 1.0);
    final fillColor =
        widget.fillColor ?? _fillColorForProgress(clampedProgress);
    final trackColor = widget.trackColor ?? AppColors.divider;

    final bar = LayoutBuilder(
      builder: (context, constraints) {
        final fillWidth = constraints.maxWidth * clampedProgress;
        return Stack(
          alignment: Alignment.centerRight,
          children: [
            Container(
              height: widget.height,
              decoration: BoxDecoration(
                color: trackColor,
                borderRadius: BorderRadius.circular(widget.height),
              ),
            ),
            AnimatedContainer(
              duration: widget.animate ? AppMotion.statusChange : Duration.zero,
              curve: AppMotion.statusCurve,
              height: widget.height,
              width: fillWidth,
              decoration: BoxDecoration(
                color: fillColor,
                borderRadius: BorderRadius.circular(widget.height),
                boxShadow: widget.showGlow
                    ? [
                        BoxShadow(
                          color: fillColor.withValues(alpha: 0.5),
                          blurRadius: 8,
                          spreadRadius: 1,
                        ),
                      ]
                    : null,
              ),
            ),
          ],
        );
      },
    );

    if (!widget.showGlow) return bar;

    return AnimatedBuilder(
      animation: _glowAnimation,
      builder: (context, child) =>
          Opacity(opacity: 0.7 + _glowAnimation.value * 0.3, child: child),
      child: bar,
    );
  }
}

/// شارة حالة الطابور: هادئ / متوسط / مزدحم.
class QueueLoadBadge extends StatelessWidget {
  const QueueLoadBadge({
    super.key,
    required this.loadLevel,
    this.compact = false,
  });

  final String loadLevel;
  final bool compact;

  String get _label {
    return switch (loadLevel) {
      'calm' => 'هادئ',
      'moderate' => 'متوسط',
      'busy' => 'مزدحم',
      _ => 'غير معروف',
    };
  }

  double get _progress {
    return switch (loadLevel) {
      'calm' => 0.2,
      'moderate' => 0.55,
      'busy' => 0.9,
      _ => 0.0,
    };
  }

  @override
  Widget build(BuildContext context) {
    if (compact) {
      return SizedBox(
        width: 56,
        child: MeridianPulse(progress: _progress, height: 3),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        Text(
          _label,
          style: Theme.of(context).textTheme.labelMedium?.copyWith(
            fontWeight: FontWeight.w600,
            color: AppColors.deepMeridian,
          ),
        ),
        const SizedBox(height: AppSpacing.xs),
        MeridianPulse(progress: _progress, height: 4),
      ],
    );
  }
}
