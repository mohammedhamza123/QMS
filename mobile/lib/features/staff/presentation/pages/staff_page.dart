import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/press_scale.dart';
import '../../../../core/widgets/smooth_value.dart';
import '../bloc/staff_bloc.dart';
import '../cubit/staff_waiting_cubit.dart';

class StaffPage extends StatefulWidget {
  const StaffPage({
    super.key,
    required this.serviceTypeId,
    required this.serviceName,
  });

  final int serviceTypeId;
  final String serviceName;

  @override
  State<StaffPage> createState() => _StaffPageState();
}

class _StaffPageState extends State<StaffPage> {
  late final StaffBloc _staffBloc;
  final _callNextFocus = FocusNode();
  final _completeFocus = FocusNode();
  final _skipFocus = FocusNode();

  @override
  void initState() {
    super.initState();
    _staffBloc = sl<StaffBloc>();
  }

  @override
  void dispose() {
    _callNextFocus.dispose();
    _completeFocus.dispose();
    _skipFocus.dispose();
    _staffBloc.close();
    super.dispose();
  }

  void _refreshWaiting(StaffWaitingCubit cubit) {
    cubit.load(widget.serviceTypeId);
  }

  KeyEventResult _handleKey(FocusNode node, KeyEvent event) {
    if (event is! KeyDownEvent) return KeyEventResult.ignored;
    final isLoading = _staffBloc.state is StaffLoading;
    if (isLoading) return KeyEventResult.ignored;

    if (event.logicalKey == LogicalKeyboardKey.enter ||
        event.logicalKey == LogicalKeyboardKey.numpadEnter) {
      if (node == _callNextFocus) {
        _staffBloc.callNext(widget.serviceTypeId);
        return KeyEventResult.handled;
      }
      if (node == _completeFocus) {
        _staffBloc.completeCurrent();
        return KeyEventResult.handled;
      }
      if (node == _skipFocus) {
        _staffBloc.skipCurrent();
        return KeyEventResult.handled;
      }
    }
    return KeyEventResult.ignored;
  }

  Future<void> _showDelayDialog(StaffWaitingCubit waitingCubit) async {
    final minutesController = TextEditingController(text: '10');
    final reasonController = TextEditingController();

    final submitted = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('الإبلاغ عن تأخير'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: minutesController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: 'دقائق التأخير'),
            ),
            TextField(
              controller: reasonController,
              decoration: const InputDecoration(labelText: 'السبب (اختياري)'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('إلغاء'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('إبلاغ'),
          ),
        ],
      ),
    );

    if (submitted != true || !mounted) return;

    final message = await waitingCubit.reportDelay(
      serviceTypeId: widget.serviceTypeId,
      delayMinutes: int.tryParse(minutesController.text.trim()) ?? 10,
      reason: reasonController.text.trim(),
    );
    if (message != null && mounted) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    return MultiBlocProvider(
      providers: [
        BlocProvider.value(value: _staffBloc),
        BlocProvider(
          create: (_) => sl<StaffWaitingCubit>()..load(widget.serviceTypeId),
        ),
      ],
      child: Builder(
        builder: (context) {
          final waitingCubit = context.read<StaffWaitingCubit>();
          return Scaffold(
            backgroundColor: AppColors.stoneMist,
            appBar: AppBar(
              title: Text(widget.serviceName),
              actions: [
                IconButton(
                  icon: const Icon(Icons.tv_outlined),
                  tooltip: 'شاشة العرض',
                  onPressed: () => context.push(
                    '/display/${widget.serviceTypeId}',
                    extra: {'serviceName': widget.serviceName},
                  ),
                ),
                IconButton(
                  icon: const Icon(Icons.refresh),
                  onPressed: () => _refreshWaiting(waitingCubit),
                ),
                IconButton(
                  icon: const Icon(Icons.schedule),
                  tooltip: 'إبلاغ تأخير',
                  onPressed: () => _showDelayDialog(waitingCubit),
                ),
              ],
            ),
            body: BlocConsumer<StaffBloc, StaffState>(
              listener: (context, state) {
                if (state is StaffFailure) {
                  ScaffoldMessenger.of(
                    context,
                  ).showSnackBar(SnackBar(content: Text(state.message)));
                }
                if (state is StaffActionSuccess) {
                  _refreshWaiting(waitingCubit);
                }
              },
              builder: (context, staffState) {
                final isLoading = staffState is StaffLoading;
                final lastTicket = staffState is StaffActionSuccess
                    ? staffState.ticketNumber
                    : null;

                return Column(
                  children: [
                    Expanded(
                      child: BlocBuilder<StaffWaitingCubit, StaffWaitingState>(
                        builder: (context, waitingState) {
                          if (waitingState is StaffWaitingLoading) {
                            return const Center(
                              child: CircularProgressIndicator(),
                            );
                          }
                          if (waitingState is StaffWaitingFailure) {
                            return Center(child: Text(waitingState.message));
                          }
                          if (waitingState is StaffWaitingLoaded) {
                            final nowServing =
                                waitingState.queueStatus['now_serving_number'];
                            return ListView(
                              padding: const EdgeInsets.all(AppSpacing.md),
                              children: [
                                _QueueSummary(
                                  nowServing: nowServing?.toString() ?? '—',
                                  waitingCount:
                                      waitingState
                                          .queueStatus['waiting_count'] ??
                                      0,
                                  estimatedWait:
                                      waitingState
                                          .queueStatus['estimated_wait_minutes'] ??
                                      0,
                                ),
                                if (lastTicket != null) ...[
                                  const SizedBox(height: AppSpacing.md),
                                  Text(
                                    'آخر إجراء: $lastTicket',
                                    textAlign: TextAlign.center,
                                    style: Theme.of(
                                      context,
                                    ).textTheme.titleMedium,
                                  ),
                                ],
                                const SizedBox(height: AppSpacing.lg),
                                Text(
                                  'قائمة الانتظار',
                                  style: Theme.of(
                                    context,
                                  ).textTheme.titleMedium,
                                ),
                                const SizedBox(height: AppSpacing.sm),
                                if (waitingState.waiting.isEmpty)
                                  const Text('لا يوجد منتظرون'),
                                ...waitingState.waiting.asMap().entries.map(
                                  (entry) => Padding(
                                    padding: const EdgeInsets.only(
                                      bottom: AppSpacing.sm,
                                    ),
                                    child: Material(
                                      color: Theme.of(
                                        context,
                                      ).colorScheme.surface,
                                      borderRadius: BorderRadius.circular(
                                        AppRadius.lg,
                                      ),
                                      clipBehavior: Clip.antiAlias,
                                      child: ListTile(
                                        title: Text(
                                          '${entry.value['ticket_number']} — ${entry.value['citizen_name']}',
                                        ),
                                        subtitle: Text(
                                          'الترتيب: ${entry.value['position']}',
                                        ),
                                      ),
                                    ),
                                  ),
                                ),
                              ],
                            );
                          }
                          return const SizedBox.shrink();
                        },
                      ),
                    ),
                    Padding(
                      padding: const EdgeInsets.all(AppSpacing.lg),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          _StaffActionButton(
                            focusNode: _callNextFocus,
                            onKeyEvent: _handleKey,
                            label: 'استدعاء التالي',
                            hint: 'Enter',
                            isPrimary: true,
                            isLoading: isLoading,
                            onPressed: () =>
                                _staffBloc.callNext(widget.serviceTypeId),
                          ),
                          const SizedBox(height: AppSpacing.md),
                          Row(
                            children: [
                              Expanded(
                                child: _StaffActionButton(
                                  focusNode: _completeFocus,
                                  onKeyEvent: _handleKey,
                                  label: 'إنهاء',
                                  hint: 'Enter',
                                  isPrimary: false,
                                  isLoading: isLoading,
                                  onPressed: () => _staffBloc.completeCurrent(),
                                ),
                              ),
                              const SizedBox(width: AppSpacing.md),
                              Expanded(
                                child: _StaffActionButton(
                                  focusNode: _skipFocus,
                                  onKeyEvent: _handleKey,
                                  label: 'تخطي',
                                  hint: 'Enter',
                                  isPrimary: false,
                                  isLoading: isLoading,
                                  onPressed: () => _staffBloc.skipCurrent(),
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ],
                );
              },
            ),
          );
        },
      ),
    );
  }
}

class _QueueSummary extends StatelessWidget {
  const _QueueSummary({
    required this.nowServing,
    required this.waitingCount,
    required this.estimatedWait,
  });

  final String nowServing;
  final int waitingCount;
  final int estimatedWait;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: AppColors.deepMeridian,
        borderRadius: BorderRadius.circular(AppRadius.lg),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _SummaryCell(label: 'الدور الحالي', value: nowServing, light: true),
          _SummaryCell(label: 'منتظرون', value: '$waitingCount', light: true),
          _SummaryCell(label: 'انتظار', value: '$estimatedWait د', light: true),
        ],
      ),
    );
  }
}

class _SummaryCell extends StatelessWidget {
  const _SummaryCell({
    required this.label,
    required this.value,
    this.light = false,
  });

  final String label;
  final String value;
  final bool light;

  @override
  Widget build(BuildContext context) {
    final color = light ? AppColors.stoneMist : AppColors.deepMeridian;
    return Column(
      children: [
        SmoothValue(
          value: value,
          style: Theme.of(context).textTheme.titleLarge?.copyWith(color: color),
        ),
        Text(
          label,
          style: Theme.of(context).textTheme.labelSmall?.copyWith(color: color),
        ),
      ],
    );
  }
}

class _StaffActionButton extends StatelessWidget {
  const _StaffActionButton({
    required this.focusNode,
    required this.onKeyEvent,
    required this.label,
    required this.hint,
    required this.isPrimary,
    required this.isLoading,
    required this.onPressed,
  });

  final FocusNode focusNode;
  final FocusOnKeyEventCallback onKeyEvent;
  final String label;
  final String hint;
  final bool isPrimary;
  final bool isLoading;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    final child = isLoading
        ? const SizedBox(
            height: 24,
            width: 24,
            child: CircularProgressIndicator(strokeWidth: 2),
          )
        : Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(
                label,
                style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  color: isPrimary ? Colors.white : AppColors.deepMeridian,
                ),
              ),
              const SizedBox(width: AppSpacing.sm),
              Text(hint, style: Theme.of(context).textTheme.labelSmall),
            ],
          );

    return PressScale(
      child: Focus(
        focusNode: focusNode,
        onKeyEvent: onKeyEvent,
        child: isPrimary
            ? FilledButton(
                onPressed: isLoading ? null : onPressed,
                style: FilledButton.styleFrom(
                  minimumSize: const Size.fromHeight(64),
                ),
                child: child,
              )
            : OutlinedButton(
                onPressed: isLoading ? null : onPressed,
                style: OutlinedButton.styleFrom(
                  minimumSize: const Size.fromHeight(48),
                ),
                child: child,
              ),
      ),
    );
  }
}
