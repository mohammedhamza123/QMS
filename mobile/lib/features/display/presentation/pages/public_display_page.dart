import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/meridian_pulse.dart';
import '../../../queue/domain/repositories/queue_repository.dart';

/// شاشة العرض العام — رقم الدور الحالي بطابع كبير يُقرأ من بعيد.
class PublicDisplayPage extends StatefulWidget {
  const PublicDisplayPage({
    super.key,
    required this.serviceTypeId,
    required this.serviceName,
    required this.institutionName,
    required this.accessToken,
  });

  final int serviceTypeId;
  final String serviceName;
  final String institutionName;
  final String accessToken;

  @override
  State<PublicDisplayPage> createState() => _PublicDisplayPageState();
}

class _PublicDisplayPageState extends State<PublicDisplayPage> {
  StreamSubscription<dynamic>? _subscription;
  int? _nowServing;
  int _waitingCount = 0;
  String? _previousServing;

  @override
  void initState() {
    super.initState();
    _subscription = sl<QueueRepository>()
        .watchQueueStatus(
          serviceTypeId: widget.serviceTypeId,
          accessToken: widget.accessToken,
        )
        .listen((status) {
          setState(() {
            if (status.nowServingNumber != _nowServing) {
              _previousServing = _nowServing?.toString();
            }
            _nowServing = status.nowServingNumber;
            _waitingCount = status.waitingCount;
          });
        });
  }

  @override
  void dispose() {
    _subscription?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final reduceMotion = SchedulerBinding
        .instance
        .platformDispatcher
        .accessibilityFeatures
        .reduceMotion;
    final servingText = _nowServing?.toString().padLeft(3, '0') ?? '---';

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        backgroundColor: AppColors.deepMeridian,
        body: SafeArea(
          child: LayoutBuilder(
            builder: (context, constraints) {
              final isWide = constraints.maxWidth > 720;
              return Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(
                      widget.institutionName,
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: AppColors.stoneMist,
                      ),
                      textAlign: TextAlign.center,
                    ),
                    Text(
                      widget.serviceName,
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: AppColors.slateMuted,
                      ),
                      textAlign: TextAlign.center,
                    ),
                    const Spacer(),
                    Text(
                      'الدور الحالي',
                      style: Theme.of(context).textTheme.headlineMedium
                          ?.copyWith(color: AppColors.stoneMist),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: AppSpacing.md),
                    AnimatedSwitcher(
                      duration: reduceMotion
                          ? Duration.zero
                          : const Duration(milliseconds: 350),
                      transitionBuilder: (child, animation) =>
                          ScaleTransition(scale: animation, child: child),
                      child: Text(
                        servingText,
                        key: ValueKey(servingText),
                        style: Theme.of(context).textTheme.displayLarge
                            ?.copyWith(
                              color: AppColors.copperGate,
                              fontSize: isWide ? 160 : 112,
                            ),
                        textAlign: TextAlign.center,
                      ),
                    ),
                    const SizedBox(height: AppSpacing.lg),
                    MeridianPulse(
                      progress: (_waitingCount / 20).clamp(0.0, 1.0),
                      height: 8,
                      trackColor: AppColors.indigoLoom.withValues(alpha: 0.4),
                      showGlow: !reduceMotion && _nowServing != null,
                    ),
                    const SizedBox(height: AppSpacing.sm),
                    Text(
                      '$_waitingCount في الانتظار',
                      style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                        color: AppColors.stoneMist,
                      ),
                      textAlign: TextAlign.center,
                    ),
                    const Spacer(flex: 2),
                    if (_previousServing != null)
                      Text(
                        'السابق: $_previousServing',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: AppColors.slateMuted,
                        ),
                        textAlign: TextAlign.center,
                      ),
                  ],
                ),
              );
            },
          ),
        ),
      ),
    );
  }
}
