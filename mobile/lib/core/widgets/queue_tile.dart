import 'package:flutter/material.dart';

import '../theme/app_spacing.dart';
import '../theme/app_surfaces.dart';
import '../theme/qms_colors.dart';
import 'app_button.dart';

class QueueTile extends StatelessWidget {
  const QueueTile({
    super.key,
    required this.name,
    required this.waitingCount,
    required this.estimatedWaitMinutes,
    this.description,
    this.onJoin,
    this.joinLabel = 'خذ دوراً',
    this.statusLabel,
    this.accent,
    this.elevated = true,
  });

  final String name;
  final int waitingCount;
  final int estimatedWaitMinutes;
  final String? description;
  final VoidCallback? onJoin;
  final String joinLabel;
  final String? statusLabel;
  final Color? accent;
  final bool elevated;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final stripe = accent ?? context.qmsColors.accent;

    return DecoratedBox(
      decoration: AppSurfaces.card(scheme, elevated: elevated),
      child: Padding(
        padding: const EdgeInsetsDirectional.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(name, style: Theme.of(context).textTheme.titleMedium),
            if (description != null && description!.isNotEmpty) ...[
              const SizedBox(height: AppSpacing.xs),
              Text(description!, style: Theme.of(context).textTheme.bodySmall),
            ],
            const SizedBox(height: AppSpacing.sm),
            Row(
              children: [
                Expanded(
                  child: _QueueMeta(
                    waitingCount: waitingCount,
                    estimatedWaitMinutes: estimatedWaitMinutes,
                    stripe: stripe,
                  ),
                ),
                if (onJoin != null)
                  AppButton(label: joinLabel, onPressed: onJoin, expand: false)
                else if (statusLabel != null)
                  Text(
                    statusLabel!,
                    style: Theme.of(context).textTheme.labelMedium,
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _QueueMeta extends StatelessWidget {
  const _QueueMeta({
    required this.waitingCount,
    required this.estimatedWaitMinutes,
    required this.stripe,
  });

  final int waitingCount;
  final int estimatedWaitMinutes;
  final Color stripe;

  @override
  Widget build(BuildContext context) {
    return Text(
      '$waitingCount منتظر • $estimatedWaitMinutes د',
      style: Theme.of(context).textTheme.bodyMedium?.copyWith(color: stripe),
    );
  }
}
