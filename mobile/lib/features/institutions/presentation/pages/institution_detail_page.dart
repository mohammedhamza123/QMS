import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/scheduling/institution_schedule.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/institution_accent.dart';
import '../../../../core/theme/qms_colors.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/institution_announcements.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/meridian_pulse.dart';
import '../../../../core/widgets/qms_page_header.dart';
import '../../../../core/widgets/queue_tile.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/status_badge.dart';
import '../../../auth/presentation/bloc/auth_bloc.dart';
import '../../../auth/presentation/bloc/auth_state.dart';
import '../../domain/entities/institution.dart';
import '../../domain/usecases/get_institutions.dart';
import '../bloc/institution_detail_cubit.dart';
import '../bloc/service_type_cubit.dart';

class InstitutionDetailPage extends StatelessWidget {
  const InstitutionDetailPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: MultiBlocProvider(
        providers: [
          BlocProvider(
            create: (_) => sl<InstitutionDetailCubit>()..load(institutionId),
          ),
          BlocProvider(
            create: (_) =>
                ServiceTypeCubit(sl<GetServiceTypes>())..load(institutionId),
          ),
        ],
        child: _InstitutionDetailBody(institutionId: institutionId),
      ),
    );
  }
}

class _InstitutionDetailBody extends StatelessWidget {
  const _InstitutionDetailBody({required this.institutionId});

  final int institutionId;

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<InstitutionDetailCubit, InstitutionDetailState>(
      builder: (context, state) {
        if (state is InstitutionDetailLoading) {
          return const Scaffold(body: SkeletonLoader());
        }
        if (state is InstitutionDetailFailure) {
          return Scaffold(
            appBar: AppBar(),
            body: ErrorState(
              message: state.message,
              onRetry: () =>
                  context.read<InstitutionDetailCubit>().load(institutionId),
            ),
          );
        }
        if (state is InstitutionDetailLoaded) {
          return _InstitutionDetailContent(
            detail: state.detail,
            institutionId: institutionId,
          );
        }
        return const SizedBox.shrink();
      },
    );
  }
}

class _InstitutionDetailContent extends StatelessWidget {
  const _InstitutionDetailContent({
    required this.detail,
    required this.institutionId,
  });

  final InstitutionDetail detail;
  final int institutionId;

  @override
  Widget build(BuildContext context) {
    final accent =
        InstitutionAccent.tryParse(detail.institution.accentColor) ??
        InstitutionAccent.forCategory(detail.institution.category);
    final desk = InstitutionSchedule.status(
      isActive: detail.institution.isActive,
      opensAt: detail.institution.opensAt,
      closesAt: detail.institution.closesAt,
    );
    final canJoin = context.select<AuthBloc, bool>((bloc) {
      final state = bloc.state;
      return state is AuthAuthenticated && state.user.isCitizen;
    });

    return Scaffold(
      body: SafeArea(
        child: CustomScrollView(
          slivers: [
            SliverToBoxAdapter(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Padding(
                    padding: const EdgeInsets.only(
                      left: AppSpacing.sm,
                      top: AppSpacing.sm,
                    ),
                    child: Align(
                      alignment: Alignment.centerRight,
                      child: IconButton(
                        icon: const Icon(Icons.arrow_forward),
                        onPressed: () => context.pop(),
                      ),
                    ),
                  ),
                  QmsPageHeader(
                    title: detail.institution.name,
                    subtitle: detail.institution.address,
                    trailing: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: AppSpacing.sm + 4,
                        vertical: AppSpacing.xs,
                      ),
                      decoration: BoxDecoration(
                        color: accent.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(AppSpacing.sm),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(
                            InstitutionAccent.categoryIcon(
                              detail.institution.category,
                            ),
                            size: 16,
                            color: accent,
                          ),
                          const SizedBox(width: AppSpacing.xs),
                          Text(
                            InstitutionAccent.categoryLabel(
                              detail.institution.category,
                            ),
                            style: Theme.of(
                              context,
                            ).textTheme.labelMedium?.copyWith(color: accent),
                          ),
                        ],
                      ),
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsetsDirectional.symmetric(
                      horizontal: AppSpacing.md,
                    ),
                    child: Row(
                      children: [
                        _DeskBadge(desk: desk),
                        const SizedBox(width: AppSpacing.sm),
                        Text(
                          'من ${detail.institution.opensAt} إلى ${detail.institution.closesAt}',
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.symmetric(
                      horizontal: AppSpacing.md,
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'حالة الطابور الآن',
                          style: Theme.of(context).textTheme.labelMedium,
                        ),
                        const SizedBox(height: AppSpacing.sm),
                        MeridianPulse(
                          progress: _queueProgress(detail.queueLoad),
                          height: 6,
                        ),
                        const SizedBox(height: AppSpacing.sm),
                        Text(
                          '${_queueLabel(detail.queueLoad)} • '
                          '${detail.totalWaiting} منتظر • '
                          '${detail.estimatedWaitMinutes} د تقريباً',
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ),
                  if (detail.announcements.isNotEmpty) ...[
                    const SizedBox(height: AppSpacing.lg),
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: AppSpacing.md,
                      ),
                      child: InstitutionAnnouncementsSection(
                        accent: accent,
                        maxBodyLines: null,
                        announcements: [
                          for (final item in detail.announcements)
                            OrgAnnouncement(
                              title: item.title,
                              body: item.body,
                              kind: item.kind,
                              isPinned: item.isPinned,
                            ),
                        ],
                      ),
                    ),
                  ],
                  const SizedBox(height: AppSpacing.lg),
                  Padding(
                    padding: const EdgeInsets.symmetric(
                      horizontal: AppSpacing.md,
                    ),
                    child: Text(
                      'الخدمات المتاحة',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                ],
              ),
            ),
            BlocBuilder<ServiceTypeCubit, ServiceTypeState>(
              builder: (context, state) {
                if (state is ServiceTypeLoading ||
                    state is ServiceTypeInitial) {
                  return const SliverFillRemaining(
                    hasScrollBody: false,
                    child: Center(child: CircularProgressIndicator()),
                  );
                }
                if (state is ServiceTypeFailure) {
                  return SliverFillRemaining(
                    hasScrollBody: false,
                    child: ErrorState(
                      message: state.message,
                      onRetry: () =>
                          context.read<ServiceTypeCubit>().load(institutionId),
                    ),
                  );
                }
                if (state is ServiceTypeLoaded) {
                  if (state.serviceTypes.isEmpty) {
                    return const SliverFillRemaining(
                      hasScrollBody: false,
                      child: EmptyState(
                        title: 'لا توجد خدمات',
                        message: 'لم تُضف خدمات لهذه المؤسسة بعد',
                      ),
                    );
                  }
                  return SliverList.separated(
                    itemCount: state.serviceTypes.length,
                    separatorBuilder: (_, __) =>
                        const SizedBox(height: AppSpacing.sm),
                    itemBuilder: (context, index) {
                      final service = state.serviceTypes[index];
                      return Padding(
                        padding: const EdgeInsetsDirectional.symmetric(
                          horizontal: AppSpacing.md,
                        ),
                        child: Entrance(
                          index: index,
                          child: QueueTile(
                            name: service.name,
                            description: service.description,
                            waitingCount: service.waitingCount,
                            estimatedWaitMinutes: service.estimatedWaitMinutes,
                            accent: accent,
                            statusLabel: _queueBlockReason(service),
                            onJoin:
                                canJoin &&
                                    desk == DeskStatus.open &&
                                    _queueBlockReason(service) == null
                                ? () => context.push(
                                    '/queue/join',
                                    extra: service,
                                  )
                                : null,
                          ),
                        ),
                      );
                    },
                  );
                }
                return const SliverToBoxAdapter(child: SizedBox.shrink());
              },
            ),
            const SliverToBoxAdapter(child: SizedBox(height: AppSpacing.xl)),
          ],
        ),
      ),
    );
  }

  String? _queueBlockReason(ServiceType service) {
    if (service.queueState == 'paused') return 'متوقف مؤقتاً';
    if (service.queueState == 'closed' || !service.isActive) return 'مغلق';
    final capacity = service.capacity;
    if (capacity != null && service.waitingCount >= capacity) {
      return 'السعة مكتملة';
    }
    return null;
  }

  double _queueProgress(String load) {
    return switch (load) {
      'calm' => 0.2,
      'moderate' => 0.55,
      'busy' => 0.9,
      _ => 0.0,
    };
  }

  String _queueLabel(String load) {
    return switch (load) {
      'calm' => 'هادئ',
      'moderate' => 'متوسط',
      'busy' => 'مزدحم',
      _ => 'غير معروف',
    };
  }
}

class _DeskBadge extends StatelessWidget {
  const _DeskBadge({required this.desk});

  final DeskStatus desk;

  @override
  Widget build(BuildContext context) {
    final colors = context.qmsColors;
    final scheme = Theme.of(context).colorScheme;
    final (label, background, foreground) = switch (desk) {
      DeskStatus.open => ('مفتوح', colors.success, colors.onSuccess),
      DeskStatus.closed => ('مغلق', colors.warning, colors.onWarning),
      DeskStatus.suspended => ('موقوف', scheme.error, scheme.onError),
    };
    return StatusBadge(
      label: label,
      background: background,
      foreground: foreground,
    );
  }
}
