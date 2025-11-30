import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_button.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/ticket_display.dart';
import '../../../auth/data/repositories/auth_repository_impl.dart';
import '../../../institutions/domain/entities/institution.dart';
import '../../domain/repositories/queue_repository.dart';
import '../bloc/queue_bloc.dart';

class TicketPage extends StatefulWidget {
  const TicketPage({super.key, this.serviceType, this.loadExisting = false});

  final ServiceType? serviceType;
  final bool loadExisting;

  @override
  State<TicketPage> createState() => _TicketPageState();
}

class _TicketPageState extends State<TicketPage> {
  StreamSubscription<dynamic>? _wsSubscription;

  @override
  void initState() {
    super.initState();
    final bloc = context.read<QueueBloc>();
    if (widget.loadExisting) {
      bloc.add(const QueueLoadMyTicketRequested());
    } else if (widget.serviceType != null) {
      bloc.add(QueueJoinRequested(serviceTypeId: widget.serviceType!.id));
    }
  }

  Future<void> _startWebSocket(int serviceTypeId) async {
    final token = await sl<AuthRepositoryImpl>().readAccessToken();
    if (token == null || !mounted) return;

    _wsSubscription?.cancel();
    _wsSubscription = sl<QueueRepository>()
        .watchQueueStatus(serviceTypeId: serviceTypeId, accessToken: token)
        .listen((status) {
          if (mounted) {
            context.read<QueueBloc>().add(QueueStatusUpdated(status));
          }
        });
  }

  @override
  void dispose() {
    _wsSubscription?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final reduceMotion = SchedulerBinding
        .instance
        .platformDispatcher
        .accessibilityFeatures
        .reduceMotion;

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(title: const Text('تذكرتي')),
        body: BlocConsumer<QueueBloc, QueueState>(
          listener: (context, state) {
            if (state is QueueLoaded) {
              _startWebSocket(state.ticket.serviceTypeId);
            }
            if (state is QueueCancelled) {
              context.go('/institutions');
            }
            if (state is QueueFailure) {
              ScaffoldMessenger.of(
                context,
              ).showSnackBar(SnackBar(content: Text(state.message)));
            }
          },
          builder: (context, state) {
            if (state is QueueLoading) {
              return const SkeletonLoader(itemCount: 2);
            }
            if (state is QueueLoaded) {
              final ticket = state.ticket;
              final live = state.liveStatus;
              final position = ticket.position;
              final waitMinutes =
                  live?.estimatedWaitMinutes ?? ticket.estimatedWaitMinutes;

              return Entrance(
                child: Padding(
                  padding: const EdgeInsetsDirectional.all(AppSpacing.lg),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      TicketDisplay(
                        ticketNumber: ticket.ticketNumber,
                        position: position,
                        estimatedWaitMinutes: waitMinutes,
                        serviceName: ticket.serviceTypeName,
                        institutionName: ticket.institutionName,
                        statusLabel: _statusLabel(ticket.status),
                        progress: progressFromPeopleAhead(ticket.peopleAhead),
                        nowServingNumber:
                            live?.nowServingNumber ?? ticket.nowServingNumber,
                        reduceMotion: reduceMotion,
                      ),
                      const Spacer(),
                      AppButton(
                        label: 'إلغاء الانتظار',
                        variant: AppButtonVariant.secondary,
                        onPressed: () => context.read<QueueBloc>().add(
                          QueueCancelRequested(ticketId: ticket.id),
                        ),
                      ),
                    ],
                  ),
                ),
              );
            }
            return const EmptyState(
              title: 'لا توجد تذكرة نشطة',
              message: 'انضم إلى طابور من دليل المؤسسات',
              icon: Icons.confirmation_number_outlined,
            );
          },
        ),
      ),
    );
  }

  String _statusLabel(String status) {
    return switch (status) {
      'waiting' => 'في الانتظار',
      'called' => 'تم الاستدعاء',
      'serving' => 'جاري الخدمة',
      'done' => 'انتهت',
      'skipped' => 'تم التخطي',
      'cancelled' => 'ملغاة',
      _ => status,
    };
  }
}
