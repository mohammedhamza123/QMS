import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_button.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/status_badge.dart';
import '../cubit/audit_log_cubit.dart';

class AuditLogPage extends StatelessWidget {
  const AuditLogPage({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<AuditLogCubit>()..load(),
      child: const _AuditLogView(),
    );
  }
}

class _AuditLogView extends StatelessWidget {
  const _AuditLogView();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('سجل التدقيق')),
      body: BlocBuilder<AuditLogCubit, AuditLogState>(
        builder: (context, state) {
          if (state is AuditLogLoading || state is AuditLogInitial) {
            return const SkeletonLoader();
          }
          if (state is AuditLogFailure) {
            return ErrorState(
              message: state.message,
              onRetry: () => context.read<AuditLogCubit>().load(),
            );
          }
          if (state is! AuditLogLoaded) return const SizedBox.shrink();
          if (state.entries.isEmpty) {
            return const EmptyState(
              title: 'لا توجد عمليات بعد',
              message: 'يظهر هنا إنشاء المؤسسات وتعديلها وإيقافها وحذفها',
              icon: Icons.history,
            );
          }
          return _AuditList(state: state);
        },
      ),
    );
  }
}

class _AuditList extends StatelessWidget {
  const _AuditList({required this.state});

  final AuditLogLoaded state;

  @override
  Widget build(BuildContext context) {
    final showMore = state.page < state.pages;
    return ListView.separated(
      padding: const EdgeInsetsDirectional.all(AppSpacing.md),
      itemCount: state.entries.length + (showMore ? 1 : 0),
      separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.sm),
      itemBuilder: (context, index) {
        if (index >= state.entries.length) {
          return AppButton(
            label: 'المزيد',
            isLoading: state.isLoadingMore,
            variant: AppButtonVariant.secondary,
            onPressed: () => context.read<AuditLogCubit>().loadMore(),
          );
        }
        return _AuditRow(entry: state.entries[index]);
      },
    );
  }
}

class _AuditRow extends StatelessWidget {
  const _AuditRow({required this.entry});

  final AuditEntry entry;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final stamp = entry.createdAt == null
        ? ''
        : DateFormat('yyyy/MM/dd HH:mm').format(entry.createdAt!);
    return DecoratedBox(
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(AppSpacing.sm + 2),
        border: Border.all(color: scheme.outlineVariant),
      ),
      child: Padding(
        padding: const EdgeInsetsDirectional.all(AppSpacing.md),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                StatusBadge(
                  label: auditActionLabel(entry.action),
                  background: scheme.primaryContainer,
                  foreground: scheme.onPrimaryContainer,
                ),
                const Spacer(),
                Text(stamp, style: Theme.of(context).textTheme.labelSmall),
              ],
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(entry.summary, style: Theme.of(context).textTheme.titleSmall),
            const SizedBox(height: AppSpacing.xs),
            Text(entry.actorName, style: Theme.of(context).textTheme.bodySmall),
          ],
        ),
      ),
    );
  }
}

String auditActionLabel(String action) {
  return switch (action) {
    'institution_created' => 'إنشاء',
    'institution_updated' => 'تعديل',
    'institution_suspended' => 'إيقاف',
    'institution_activated' => 'تفعيل',
    'institution_deleted' => 'حذف',
    _ => action,
  };
}
