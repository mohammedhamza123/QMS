import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/soft_card.dart';
import '../cubit/notifications_cubit.dart';

class NotificationsPage extends StatelessWidget {
  const NotificationsPage({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<NotificationsCubit>()..load(),
      child: Scaffold(
        appBar: AppBar(
          title: const Text('الإشعارات'),
          actions: [
            IconButton(
              icon: const Icon(Icons.refresh),
              onPressed: () => context.read<NotificationsCubit>().load(),
            ),
          ],
        ),
        body: BlocBuilder<NotificationsCubit, NotificationsState>(
          builder: (context, state) {
            if (state is NotificationsLoading) {
              return const SkeletonLoader();
            }
            if (state is NotificationsFailure) {
              return ErrorState(
                message: state.message,
                onRetry: () => context.read<NotificationsCubit>().load(),
              );
            }
            if (state is NotificationsLoaded) {
              return _NotificationsList(notifications: state.notifications);
            }
            return const SizedBox.shrink();
          },
        ),
      ),
    );
  }
}

class _NotificationsList extends StatelessWidget {
  const _NotificationsList({required this.notifications});

  final List<Map<String, dynamic>> notifications;

  @override
  Widget build(BuildContext context) {
    if (notifications.isEmpty) {
      return const EmptyState(
        title: 'لا توجد إشعارات',
        message: 'عند حجز دور أو اقترابه يظهر التنبيه هنا وعلى جوالك',
        icon: Icons.notifications_none_outlined,
      );
    }
    return ListView.separated(
      clipBehavior: Clip.none,
      padding: const EdgeInsets.all(AppSpacing.md),
      itemCount: notifications.length,
      separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.sm),
      itemBuilder: (context, index) {
        return Entrance(
          index: index,
          child: _NotificationCard(item: notifications[index]),
        );
      },
    );
  }
}

class _NoticeVisual {
  const _NoticeVisual(this.icon, this.color);

  final IconData icon;
  final Color color;
}

_NoticeVisual _visualFor(String event) {
  return switch (event) {
    'turn_arrived' || 'turn_next' => const _NoticeVisual(
      Icons.campaign_outlined,
      AppColors.copperGate,
    ),
    'turn_approaching' => const _NoticeVisual(
      Icons.timelapse,
      AppColors.amberQueue,
    ),
    'ticket_created' => const _NoticeVisual(
      Icons.confirmation_number_outlined,
      AppColors.oliveSignal,
    ),
    'ticket_skipped' => const _NoticeVisual(
      Icons.skip_next_outlined,
      AppColors.roseAlert,
    ),
    'service_delayed' || 'queue_paused' => const _NoticeVisual(
      Icons.pause_circle_outline,
      AppColors.amberQueue,
    ),
    'queue_closed' => const _NoticeVisual(Icons.block, AppColors.roseAlert),
    'queue_opened' => const _NoticeVisual(
      Icons.play_circle_outline,
      AppColors.oliveSignal,
    ),
    'announcement' => const _NoticeVisual(
      Icons.campaign_outlined,
      AppColors.indigoLoom,
    ),
    _ => const _NoticeVisual(
      Icons.notifications_none_outlined,
      AppColors.slateMuted,
    ),
  };
}

class _NotificationCard extends StatelessWidget {
  const _NotificationCard({required this.item});

  final Map<String, dynamic> item;

  @override
  Widget build(BuildContext context) {
    final createdAt = DateTime.tryParse(item['created_at'] as String? ?? '');
    final visual = _visualFor(item['event'] as String? ?? '');
    return SoftCard(
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          CircleAvatar(
            backgroundColor: visual.color.withValues(alpha: 0.15),
            child: Icon(visual.icon, color: visual.color),
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  item['title'] as String? ?? '',
                  style: Theme.of(context).textTheme.titleSmall,
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(item['body'] as String? ?? ''),
                if (createdAt != null) ...[
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    DateFormat('yyyy/MM/dd HH:mm').format(createdAt.toLocal()),
                    style: Theme.of(context).textTheme.labelSmall,
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}
