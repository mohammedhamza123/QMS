import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/status_badge.dart';
import '../cubit/management_cubits.dart';

class AnnouncementsAdminPage extends StatelessWidget {
  const AnnouncementsAdminPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<AnnouncementsAdminCubit>()..load(institutionId),
      child: Scaffold(
        appBar: AppBar(title: const Text('الإعلانات')),
        floatingActionButton: Builder(
          builder: (buttonContext) {
            return FloatingActionButton.extended(
              onPressed: () => _showForm(buttonContext),
              icon: const Icon(Icons.campaign_outlined),
              label: const Text('إعلان جديد'),
            );
          },
        ),
        body: BlocConsumer<AnnouncementsAdminCubit, AnnouncementsAdminState>(
          listener: (context, state) {
            if (state is AnnouncementsAdminFailure) {
              ScaffoldMessenger.of(
                context,
              ).showSnackBar(SnackBar(content: Text(state.message)));
            }
          },
          builder: (context, state) {
            if (state is AnnouncementsAdminLoading ||
                state is AnnouncementsAdminInitial) {
              return const SkeletonLoader();
            }
            if (state is AnnouncementsAdminFailure) {
              return ErrorState(
                message: state.message,
                onRetry: () =>
                    context.read<AnnouncementsAdminCubit>().load(institutionId),
              );
            }
            if (state is AnnouncementsAdminLoaded) {
              if (state.items.isEmpty) {
                return const EmptyState(
                  title: 'لا توجد إعلانات',
                  message: 'أضف إعلاناً ليظهر في دليل المؤسسة',
                );
              }
              return ListView.separated(
                padding: const EdgeInsets.all(AppSpacing.md),
                itemCount: state.items.length,
                separatorBuilder: (_, __) =>
                    const SizedBox(height: AppSpacing.sm),
                itemBuilder: (context, index) {
                  return _AnnouncementTile(
                    item: state.items[index],
                    onEdit: () => _showForm(context, item: state.items[index]),
                    onDelete: () => _deleteAnnouncement(
                      context,
                      state.items[index]['id'] as int,
                    ),
                  );
                },
              );
            }
            return const SizedBox.shrink();
          },
        ),
      ),
    );
  }

  Future<void> _showForm(BuildContext context, {Map<String, dynamic>? item}) {
    final cubit = context.read<AnnouncementsAdminCubit>();
    return showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (sheetContext) {
        return _AnnouncementForm(
          item: item,
          onSave: (payload) async {
            final id = item?['id'] as int?;
            final message = id == null
                ? await cubit.create(institutionId, payload)
                : await cubit.update(institutionId, id, payload);
            if (message == null && sheetContext.mounted) {
              Navigator.pop(sheetContext);
            }
            return message;
          },
        );
      },
    );
  }

  Future<void> _deleteAnnouncement(
    BuildContext context,
    int announcementId,
  ) async {
    final message = await context.read<AnnouncementsAdminCubit>().delete(
      institutionId,
      announcementId,
    );
    if (message == null || !context.mounted) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }
}

class _AnnouncementTile extends StatelessWidget {
  const _AnnouncementTile({
    required this.item,
    required this.onEdit,
    required this.onDelete,
  });

  final Map<String, dynamic> item;
  final VoidCallback onEdit;
  final VoidCallback onDelete;

  @override
  Widget build(BuildContext context) {
    final pinned = item['is_pinned'] as bool? ?? false;
    final active = item['is_active'] as bool? ?? true;
    return ListTile(
      title: Text(item['title'] as String),
      subtitle: Text(
        item['body'] as String,
        maxLines: 2,
        overflow: TextOverflow.ellipsis,
      ),
      leading: StatusBadge(
        label: pinned ? 'مثبّت' : _kindLabel(item['kind'] as String),
        background: Theme.of(context).colorScheme.secondaryContainer,
        foreground: Theme.of(context).colorScheme.onSecondaryContainer,
      ),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (!active)
            StatusBadge(
              label: 'مخفي',
              background: Theme.of(context).colorScheme.errorContainer,
              foreground: Theme.of(context).colorScheme.onErrorContainer,
            ),
          IconButton(onPressed: onEdit, icon: const Icon(Icons.edit_outlined)),
          IconButton(
            onPressed: onDelete,
            icon: const Icon(Icons.delete_outline),
          ),
        ],
      ),
    );
  }
}

class _AnnouncementForm extends StatefulWidget {
  const _AnnouncementForm({required this.onSave, this.item});

  final Map<String, dynamic>? item;
  final Future<String?> Function(Map<String, dynamic> payload) onSave;

  @override
  State<_AnnouncementForm> createState() => _AnnouncementFormState();
}

class _AnnouncementFormState extends State<_AnnouncementForm> {
  late final TextEditingController _title;
  late final TextEditingController _body;
  late String _kind;
  late bool _pinned;
  late bool _active;
  DateTime? _startsAt;
  DateTime? _expiresAt;
  String? _error;

  static const int _minTextLength = 3;
  static const int _datePartWidth = 2;
  static const int _yearsBack = 1;
  static const int _yearsForward = 2;

  @override
  void initState() {
    super.initState();
    final item = widget.item;
    _title = TextEditingController(text: item?['title'] as String? ?? '');
    _body = TextEditingController(text: item?['body'] as String? ?? '');
    _startsAt = _parseDate(item?['starts_at']);
    _expiresAt = _parseDate(item?['expires_at']);
    _kind = item?['kind'] as String? ?? 'notice';
    _pinned = item?['is_pinned'] as bool? ?? false;
    _active = item?['is_active'] as bool? ?? true;
  }

  @override
  void dispose() {
    _title.dispose();
    _body.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(
        left: AppSpacing.lg,
        right: AppSpacing.lg,
        top: AppSpacing.lg,
        bottom: MediaQuery.of(context).viewInsets.bottom + AppSpacing.lg,
      ),
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: _title,
              decoration: const InputDecoration(labelText: 'العنوان'),
            ),
            TextField(
              controller: _body,
              decoration: const InputDecoration(labelText: 'النص'),
              maxLines: 3,
            ),
            DropdownButtonFormField<String>(
              value: _kind,
              decoration: const InputDecoration(labelText: 'النوع'),
              items: const [
                DropdownMenuItem(value: 'notice', child: Text('تنبيه')),
                DropdownMenuItem(value: 'offer', child: Text('عرض')),
                DropdownMenuItem(value: 'closure', child: Text('إغلاق')),
              ],
              onChanged: (value) => setState(() => _kind = value ?? 'notice'),
            ),
            _windowField(
              label: 'يبدأ في',
              value: _startsAt,
              onPick: () => _pickWindow(isStart: true),
              onClear: () => setState(() => _startsAt = null),
            ),
            _windowField(
              label: 'ينتهي في',
              value: _expiresAt,
              onPick: () => _pickWindow(isStart: false),
              onClear: () => setState(() => _expiresAt = null),
            ),
            if (_error != null) ...[
              Text(
                _error!,
                style: TextStyle(color: Theme.of(context).colorScheme.error),
              ),
            ],
            SwitchListTile(
              title: const Text('تثبيت في أعلى الدليل'),
              value: _pinned,
              onChanged: (value) => setState(() => _pinned = value),
            ),
            SwitchListTile(
              title: const Text('ظاهر للمواطنين'),
              value: _active,
              onChanged: (value) => setState(() => _active = value),
            ),
            const SizedBox(height: AppSpacing.md),
            FilledButton(onPressed: _submit, child: const Text('حفظ')),
          ],
        ),
      ),
    );
  }

  Future<void> _submit() async {
    final problem = _validate();
    if (problem != null) {
      setState(() => _error = problem);
      return;
    }
    final message = await widget.onSave({
      'title': _title.text.trim(),
      'body': _body.text.trim(),
      'kind': _kind,
      'is_pinned': _pinned,
      'is_active': _active,
      'starts_at': _startsAt?.toUtc().toIso8601String(),
      'expires_at': _expiresAt?.toUtc().toIso8601String(),
    });
    if (!mounted) return;
    setState(() => _error = message);
  }

  String? _validate() {
    if (_title.text.trim().length < _minTextLength) {
      return 'العنوان يجب أن يكون 3 أحرف على الأقل';
    }
    if (_body.text.trim().length < _minTextLength) {
      return 'النص يجب أن يكون 3 أحرف على الأقل';
    }
    final start = _startsAt;
    final end = _expiresAt;
    if (start != null && end != null && !start.isBefore(end)) {
      return 'بداية الإعلان يجب أن تسبق نهايته';
    }
    return null;
  }

  Widget _windowField({
    required String label,
    required DateTime? value,
    required VoidCallback onPick,
    required VoidCallback onClear,
  }) {
    return ListTile(
      contentPadding: EdgeInsets.zero,
      title: Text(label),
      subtitle: Text(value == null ? 'اختياري' : _formatWindow(value)),
      trailing: value == null
          ? const Icon(Icons.event_outlined)
          : IconButton(onPressed: onClear, icon: const Icon(Icons.close)),
      onTap: onPick,
    );
  }

  Future<void> _pickWindow({required bool isStart}) async {
    final now = DateTime.now();
    final current = isStart ? _startsAt : _expiresAt;
    final date = await showDatePicker(
      context: context,
      initialDate: current ?? now,
      firstDate: DateTime(now.year - _yearsBack),
      lastDate: DateTime(now.year + _yearsForward),
    );
    if (date == null || !mounted) return;
    final time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(current ?? now),
      builder: (context, child) {
        return MediaQuery(
          data: MediaQuery.of(context).copyWith(alwaysUse24HourFormat: false),
          child: child ?? const SizedBox.shrink(),
        );
      },
    );
    if (!mounted) return;
    final picked = DateTime(
      date.year,
      date.month,
      date.day,
      time?.hour ?? current?.hour ?? now.hour,
      time?.minute ?? current?.minute ?? now.minute,
    );
    setState(() {
      if (isStart) {
        _startsAt = picked;
      } else {
        _expiresAt = picked;
      }
      _error = null;
    });
  }

  String _formatWindow(DateTime value) {
    final month = value.month.toString().padLeft(_datePartWidth, '0');
    final day = value.day.toString().padLeft(_datePartWidth, '0');
    final hour = value.hour.toString().padLeft(_datePartWidth, '0');
    final minute = value.minute.toString().padLeft(_datePartWidth, '0');
    return '${value.year}-$month-$day $hour:$minute';
  }
}

DateTime? _parseDate(Object? value) {
  final raw = value as String?;
  if (raw == null || raw.isEmpty) return null;
  final parsed = DateTime.tryParse(raw);
  if (parsed == null) return null;
  if (_hasTimeZone(raw)) return parsed.toLocal();
  return DateTime.utc(
    parsed.year,
    parsed.month,
    parsed.day,
    parsed.hour,
    parsed.minute,
  ).toLocal();
}

bool _hasTimeZone(String raw) {
  if (raw.endsWith('Z') || raw.contains('+')) return true;
  return RegExp(r'-\d{2}:\d{2}$').hasMatch(raw);
}

String _kindLabel(String kind) {
  return switch (kind) {
    'offer' => 'عرض',
    'closure' => 'إغلاق',
    _ => 'تنبيه',
  };
}
