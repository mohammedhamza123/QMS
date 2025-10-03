import 'package:flutter/material.dart';

import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';
import 'meridian_pulse.dart';
import 'smooth_value.dart';

/// حصة المتبقي من الطابور: عند صفر منتظرين أمامك يصبح التقدّم مكتملاً.
double progressFromPeopleAhead(int peopleAhead) {
  if (peopleAhead <= 0) return 1;
  return 1 / (peopleAhead + 1);
}

class TicketDisplay extends StatelessWidget {
  const TicketDisplay({
    super.key,
    required this.ticketNumber,
    required this.position,
    required this.estimatedWaitMinutes,
    required this.serviceName,
    required this.institutionName,
    required this.statusLabel,
    required this.progress,
    this.nowServingNumber,
    this.reduceMotion = false,
  });

  final int ticketNumber;
  final int position;
  final int estimatedWaitMinutes;
  final String serviceName;
  final String institutionName;
  final String statusLabel;
  final double progress;
  final int? nowServingNumber;
  final bool reduceMotion;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _TicketNumberPlate(
          ticketNumber: ticketNumber,
          serviceName: serviceName,
          institutionName: institutionName,
          reduceMotion: reduceMotion,
        ),
        const SizedBox(height: AppSpacing.lg),
        Text(
          'تقدّمك في الطابور',
          style: Theme.of(context).textTheme.labelMedium,
        ),
        const SizedBox(height: AppSpacing.sm),
        MeridianPulse(
          progress: progress,
          height: 6,
          showGlow: !reduceMotion && position <= 3,
        ),
        const SizedBox(height: AppSpacing.lg),
        _TicketFact(
          label: 'ترتيبك',
          value: '$position',
          reduceMotion: reduceMotion,
        ),
        _TicketFact(
          label: 'الوقت المتوقع',
          value: '$estimatedWaitMinutes د',
          reduceMotion: reduceMotion,
        ),
        _TicketFact(
          label: 'الدور الحالي',
          value: '${nowServingNumber ?? '—'}',
          reduceMotion: reduceMotion,
        ),
        _TicketFact(
          label: 'الحالة',
          value: statusLabel,
          reduceMotion: reduceMotion,
        ),
      ],
    );
  }
}

class _TicketNumberPlate extends StatelessWidget {
  const _TicketNumberPlate({
    required this.ticketNumber,
    required this.serviceName,
    required this.institutionName,
    required this.reduceMotion,
  });

  static const double _shadowAlpha = 0.16;
  static const double _shadowBlur = 24;
  static const double _shadowOffset = 12;
  static const double _numberScaleIn = 0.94;
  static const double _captionAlpha = 0.8;

  final int ticketNumber;
  final String serviceName;
  final String institutionName;
  final bool reduceMotion;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DecoratedBox(
      decoration: BoxDecoration(
        color: scheme.inverseSurface,
        borderRadius: BorderRadius.circular(AppRadius.lg),
        boxShadow: [
          BoxShadow(
            color: scheme.shadow.withValues(alpha: _shadowAlpha),
            blurRadius: _shadowBlur,
            offset: const Offset(0, _shadowOffset),
          ),
        ],
      ),
      child: Padding(
        padding: const EdgeInsetsDirectional.all(AppSpacing.xl),
        child: Column(
          children: [
            Text(
              'رقم دورك',
              style: Theme.of(
                context,
              ).textTheme.labelMedium?.copyWith(color: scheme.onInverseSurface),
            ),
            const SizedBox(height: AppSpacing.sm),
            _AnimatedTicketNumber(
              ticketNumber: ticketNumber,
              reduceMotion: reduceMotion,
              color: scheme.secondary,
              style: Theme.of(context).textTheme.displayMedium,
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              serviceName,
              style: Theme.of(
                context,
              ).textTheme.bodyMedium?.copyWith(color: scheme.onInverseSurface),
            ),
            Text(
              institutionName,
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: scheme.onInverseSurface.withValues(alpha: _captionAlpha),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _AnimatedTicketNumber extends StatelessWidget {
  const _AnimatedTicketNumber({
    required this.ticketNumber,
    required this.reduceMotion,
    required this.color,
    required this.style,
  });

  final int ticketNumber;
  final bool reduceMotion;
  final Color color;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    return AnimatedSwitcher(
      duration: reduceMotion ? Duration.zero : AppMotion.statusChange,
      switchInCurve: AppMotion.enter,
      switchOutCurve: AppMotion.exit,
      transitionBuilder: (child, animation) {
        return FadeTransition(
          opacity: animation,
          child: ScaleTransition(
            scale: Tween<double>(
              begin: _TicketNumberPlate._numberScaleIn,
              end: 1,
            ).animate(animation),
            child: child,
          ),
        );
      },
      child: Text(
        '$ticketNumber',
        key: ValueKey<int>(ticketNumber),
        style: style?.copyWith(
          color: color,
          fontFeatures: const [FontFeature.tabularFigures()],
        ),
      ),
    );
  }
}

class _TicketFact extends StatelessWidget {
  const _TicketFact({
    required this.label,
    required this.value,
    required this.reduceMotion,
  });

  final String label;
  final String value;
  final bool reduceMotion;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsetsDirectional.only(bottom: AppSpacing.sm),
      child: Row(
        children: [
          Expanded(
            child: Text(label, style: Theme.of(context).textTheme.bodyMedium),
          ),
          SmoothValue(
            value: value,
            reduceMotion: reduceMotion,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              fontFeatures: const [FontFeature.tabularFigures()],
            ),
          ),
        ],
      ),
    );
  }
}
