import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/scheduling/institution_schedule.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_button.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/soft_card.dart';
import '../cubit/management_cubits.dart';

class WorkingHoursPage extends StatelessWidget {
  const WorkingHoursPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<WorkingHoursCubit>()..load(institutionId),
      child: Scaffold(
        appBar: AppBar(title: const Text('وقت العمل')),
        body: BlocBuilder<WorkingHoursCubit, WorkingHoursState>(
          builder: (context, state) {
            if (state is WorkingHoursLoading || state is WorkingHoursInitial) {
              return const SkeletonLoader();
            }
            if (state is WorkingHoursFailure) {
              return ErrorState(
                message: state.message,
                onRetry: () =>
                    context.read<WorkingHoursCubit>().load(institutionId),
              );
            }
            if (state is WorkingHoursLoaded) {
              return _HoursEditor(
                institutionId: institutionId,
                institution: state.institution,
              );
            }
            return const SizedBox.shrink();
          },
        ),
      ),
    );
  }
}

class _HoursEditor extends StatefulWidget {
  const _HoursEditor({required this.institutionId, required this.institution});

  final int institutionId;
  final Map<String, dynamic> institution;

  @override
  State<_HoursEditor> createState() => _HoursEditorState();
}

class _HoursEditorState extends State<_HoursEditor> {
  static const int _clockWidth = 2;
  static const int _defaultOpenHour = 8;
  static const int _minutesPerHour = 60;

  late TimeOfDay _opens;
  late TimeOfDay _closes;
  String? _error;
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    _opens = _clockOf(widget.institution['opens_at'], _defaultOpenHour);
    _closes = _clockOf(widget.institution['closes_at'], _defaultOpenHour);
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(AppSpacing.lg),
      children: [
        Text(
          'يظهر هذا الوقت للمواطنين، ولا يمكنهم الانضمام للطابور إلا أثناء الدوام.',
          style: Theme.of(context).textTheme.bodyMedium,
        ),
        const SizedBox(height: AppSpacing.lg),
        _timeChoices(),
        const SizedBox(height: AppSpacing.md),
        _hoursSummary(),
        if (_error != null) _errorText(),
        const SizedBox(height: AppSpacing.xl),
        AppButton(label: 'حفظ وقت العمل', isLoading: _saving, onPressed: _save),
      ],
    );
  }

  Widget _timeChoices() {
    return Row(
      children: [
        Expanded(
          child: _TimeTile(
            label: 'وقت الفتح',
            value: _formatPeriod(_opens),
            onTap: () => _pick(isOpening: true),
          ),
        ),
        const SizedBox(width: AppSpacing.md),
        Expanded(
          child: _TimeTile(
            label: 'وقت الإغلاق',
            value: _formatPeriod(_closes),
            onTap: () => _pick(isOpening: false),
          ),
        ),
      ],
    );
  }

  Widget _hoursSummary() {
    final desk = InstitutionSchedule.status(
      isActive: widget.institution['is_active'] as bool? ?? true,
      opensAt: _format(_opens),
      closesAt: _format(_closes),
    );
    return Text(
      'من ${_formatPeriod(_opens)} إلى ${_formatPeriod(_closes)} • ${_deskLabel(desk)}',
      style: Theme.of(context).textTheme.titleSmall,
    );
  }

  Widget _errorText() {
    return Padding(
      padding: const EdgeInsets.only(top: AppSpacing.sm),
      child: Text(
        _error!,
        style: TextStyle(color: Theme.of(context).colorScheme.error),
      ),
    );
  }

  Future<void> _pick({required bool isOpening}) async {
    final picked = await showTimePicker(
      context: context,
      initialTime: isOpening ? _opens : _closes,
      builder: (context, child) {
        return MediaQuery(
          data: MediaQuery.of(context).copyWith(alwaysUse24HourFormat: false),
          child: child ?? const SizedBox.shrink(),
        );
      },
    );
    if (picked == null) return;
    setState(() {
      if (isOpening) {
        _opens = picked;
      } else {
        _closes = picked;
      }
      _error = null;
    });
  }

  Future<void> _save() async {
    final problem = _validate();
    if (problem != null) {
      setState(() => _error = problem);
      return;
    }
    setState(() => _saving = true);
    final message = await context.read<WorkingHoursCubit>().save(
      widget.institutionId,
      {
        'opens_at': '${_format(_opens)}:00',
        'closes_at': '${_format(_closes)}:00',
      },
    );
    if (!mounted) return;
    setState(() {
      _saving = false;
      _error = message;
    });
    if (message != null) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(const SnackBar(content: Text('تم حفظ وقت العمل')));
  }

  String? _validate() {
    if (_minutes(_opens) >= _minutes(_closes)) {
      return 'وقت الفتح يجب أن يسبق وقت الإغلاق';
    }
    return null;
  }

  TimeOfDay _clockOf(Object? value, int fallbackHour) {
    final raw = value as String? ?? '';
    final parts = raw.split(':');
    final hour = parts.isNotEmpty ? int.tryParse(parts[0]) : null;
    final minute = parts.length > 1 ? int.tryParse(parts[1]) : null;
    return TimeOfDay(hour: hour ?? fallbackHour, minute: minute ?? 0);
  }

  String _format(TimeOfDay time) {
    final hour = time.hour.toString().padLeft(_clockWidth, '0');
    final minute = time.minute.toString().padLeft(_clockWidth, '0');
    return '$hour:$minute';
  }

  String _formatPeriod(TimeOfDay time) {
    final isMorning = time.period == DayPeriod.am;
    final hour = time.hourOfPeriod == 0 ? 12 : time.hourOfPeriod;
    final minute = time.minute.toString().padLeft(_clockWidth, '0');
    return '$hour:$minute ${isMorning ? 'صباحاً' : 'مساءً'}';
  }

  int _minutes(TimeOfDay time) => time.hour * _minutesPerHour + time.minute;

  String _deskLabel(DeskStatus desk) {
    return switch (desk) {
      DeskStatus.open => 'مفتوحة الآن',
      DeskStatus.closed => 'مغلقة الآن',
      DeskStatus.suspended => 'موقوفة',
    };
  }
}

class _TimeTile extends StatelessWidget {
  const _TimeTile({
    required this.label,
    required this.value,
    required this.onTap,
  });

  final String label;
  final String value;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return SoftCard(
      onTap: onTap,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: Theme.of(context).textTheme.labelMedium),
          const SizedBox(height: AppSpacing.xs),
          Text(value, style: Theme.of(context).textTheme.headlineSmall),
        ],
      ),
    );
  }
}
