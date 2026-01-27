import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:image_picker/image_picker.dart';
import 'package:image_picker_android/image_picker_android.dart';
import 'package:image_picker_platform_interface/image_picker_platform_interface.dart';

import '../../../../core/constants/api_config.dart';
import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/institution_accent.dart';
import '../../../../core/theme/qms_colors.dart';
import '../../../../core/widgets/app_button.dart';
import '../../../../core/widgets/app_text_field.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../../core/widgets/status_badge.dart';
import '../cubit/management_cubits.dart';

class InstitutionsAdminPage extends StatelessWidget {
  const InstitutionsAdminPage({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<InstitutionsAdminCubit>()..load(),
      child: BlocListener<InstitutionsAdminCubit, InstitutionsAdminState>(
        listener: (context, state) {
          if (state is InstitutionsAdminFailure) {
            ScaffoldMessenger.of(
              context,
            ).showSnackBar(SnackBar(content: Text(state.message)));
          }
        },
        child: Scaffold(
          appBar: AppBar(title: const Text('إدارة المؤسسات')),
          floatingActionButton: Builder(
            builder: (buttonContext) {
              return FloatingActionButton.extended(
                onPressed: () async {
                  final created = await buttonContext.push<bool>(
                    '/admin/institutions/new',
                  );
                  if (created == true && buttonContext.mounted) {
                    buttonContext.read<InstitutionsAdminCubit>().load();
                  }
                },
                icon: const Icon(Icons.add),
                label: const Text('مؤسسة جديدة'),
              );
            },
          ),
          body: Column(
            children: [
              const _InstitutionSearch(),
              Expanded(
                child:
                    BlocBuilder<InstitutionsAdminCubit, InstitutionsAdminState>(
                      builder: (context, state) {
                        if (state is InstitutionsAdminLoading ||
                            state is InstitutionsAdminInitial) {
                          return const SkeletonLoader();
                        }
                        if (state is InstitutionsAdminFailure) {
                          return ErrorState(
                            message: state.message,
                            onRetry: () =>
                                context.read<InstitutionsAdminCubit>().load(),
                          );
                        }
                        if (state is! InstitutionsAdminLoaded)
                          return const SizedBox.shrink();
                        if (state.institutions.isEmpty) {
                          return const EmptyState(
                            title: 'لا توجد مؤسسات',
                            message: 'أنشئ أول مؤسسة من زر الإضافة',
                            icon: Icons.domain_outlined,
                          );
                        }
                        return ListView.separated(
                          padding: const EdgeInsetsDirectional.all(
                            AppSpacing.md,
                          ),
                          itemCount: state.institutions.length,
                          separatorBuilder: (_, __) =>
                              const SizedBox(height: AppSpacing.sm),
                          itemBuilder: (context, index) {
                            return _InstitutionAdminTile(
                              item: state.institutions[index],
                            );
                          },
                        );
                      },
                    ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class InstitutionFormPage extends StatefulWidget {
  const InstitutionFormPage({super.key, this.institution});

  final Map<String, dynamic>? institution;

  @override
  State<InstitutionFormPage> createState() => _InstitutionFormPageState();
}

class _InstitutionFormPageState extends State<InstitutionFormPage> {
  final _formKey = GlobalKey<FormState>();
  late final TextEditingController _nameController;
  late final TextEditingController _addressController;
  late final TextEditingController _descriptionController;
  late final TextEditingController _adminNameController;
  late final TextEditingController _adminPhoneController;
  String? _storedLogoUrl;
  Uint8List? _pickedLogoBytes;
  String? _pickedLogoPath;
  String? _pickedLogoName;
  String? _accentColor;
  String _category = 'government';
  bool _isActive = true;
  bool _saving = false;
  late TimeOfDay _opensAt;
  late TimeOfDay _closesAt;

  static const double _logoMaxEdge = 1024;
  static const int _logoQuality = 85;
  static const int _clockWidth = 2;
  static const int _defaultOpenHour = 8;
  static const int _defaultCloseHour = 16;
  static const int _minutesPerHour = 60;
  static final RegExp _phonePattern = RegExp(r'^09\d{8}$');

  bool get _isEdit => widget.institution != null;

  @override
  void initState() {
    super.initState();
    final item = widget.institution;
    _nameController = TextEditingController(
      text: item?['name'] as String? ?? '',
    );
    _addressController = TextEditingController(
      text: item?['address'] as String? ?? '',
    );
    _descriptionController = TextEditingController(
      text: item?['description'] as String? ?? '',
    );
    _opensAt = _clockOf(item?['opens_at'], _defaultOpenHour);
    _closesAt = _clockOf(item?['closes_at'], _defaultCloseHour);
    _adminNameController = TextEditingController();
    _adminPhoneController = TextEditingController();
    _storedLogoUrl = item?['logo_url'] as String?;
    _accentColor = (item?['accent_color'] as String?)?.toUpperCase();
    _category = item?['category'] as String? ?? 'government';
    _isActive = item?['is_active'] as bool? ?? true;
  }

  @override
  void dispose() {
    _nameController.dispose();
    _addressController.dispose();
    _descriptionController.dispose();
    _adminNameController.dispose();
    _adminPhoneController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<InstitutionsAdminCubit>(),
      child: Scaffold(
        appBar: AppBar(title: Text(_isEdit ? 'تعديل مؤسسة' : 'مؤسسة جديدة')),
        body: Form(
          key: _formKey,
          child: ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              TextFormField(
                controller: _nameController,
                decoration: const InputDecoration(labelText: 'اسم المؤسسة'),
                validator: (v) =>
                    v == null || v.length < 3 ? 'الاسم قصير' : null,
              ),
              const SizedBox(height: AppSpacing.md),
              TextFormField(
                controller: _addressController,
                decoration: const InputDecoration(labelText: 'العنوان'),
                validator: (v) =>
                    v == null || v.length < 3 ? 'العنوان قصير' : null,
              ),
              const SizedBox(height: AppSpacing.md),
              TextFormField(
                controller: _descriptionController,
                decoration: const InputDecoration(labelText: 'الوصف'),
                maxLines: 2,
              ),
              const SizedBox(height: AppSpacing.md),
              DropdownButtonFormField<String>(
                value: _category,
                decoration: const InputDecoration(labelText: 'التصنيف'),
                items: const [
                  DropdownMenuItem(value: 'government', child: Text('حكومي')),
                  DropdownMenuItem(value: 'municipality', child: Text('بلدية')),
                  DropdownMenuItem(value: 'bank', child: Text('بنك')),
                  DropdownMenuItem(value: 'hospital', child: Text('مستشفى')),
                  DropdownMenuItem(value: 'telecom', child: Text('اتصالات')),
                ],
                onChanged: (v) => setState(() => _category = v ?? 'government'),
              ),
              const SizedBox(height: AppSpacing.md),
              _hoursFields(),
              const SizedBox(height: AppSpacing.md),
              _LogoPicker(
                storedLogoUrl: _storedLogoUrl,
                pickedBytes: _pickedLogoBytes,
                onPick: _pickLogo,
                onClear: _clearLogo,
              ),
              const SizedBox(height: AppSpacing.md),
              _AccentPalette(
                selected: _accentColor,
                onSelected: (hex) => setState(() => _accentColor = hex),
              ),
              if (_isEdit) ...[
                const SizedBox(height: AppSpacing.md),
                SwitchListTile(
                  title: const Text('نشطة'),
                  value: _isActive,
                  onChanged: (v) => setState(() => _isActive = v),
                ),
              ],
              if (!_isEdit) ...[
                const SizedBox(height: AppSpacing.lg),
                Text(
                  'حساب المدير',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
                const SizedBox(height: AppSpacing.md),
                TextFormField(
                  controller: _adminNameController,
                  decoration: const InputDecoration(labelText: 'اسم المدير'),
                  validator: (value) => value == null || value.trim().length < 3
                      ? 'الاسم قصير'
                      : null,
                ),
                const SizedBox(height: AppSpacing.md),
                TextFormField(
                  controller: _adminPhoneController,
                  keyboardType: TextInputType.phone,
                  decoration: const InputDecoration(labelText: 'هاتف المدير'),
                  validator: (value) =>
                      _phonePattern.hasMatch(value?.trim() ?? '')
                      ? null
                      : 'الصيغة 09XXXXXXXX',
                ),
                const SizedBox(height: AppSpacing.sm),
                Text(
                  'سيُنشئ الخادم كلمة مرور وتظهر مرة واحدة بعد الحفظ',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
              const SizedBox(height: AppSpacing.xl),
              Builder(
                builder: (buttonContext) {
                  return AppButton(
                    label: _isEdit ? 'حفظ' : 'إنشاء',
                    isLoading: _saving,
                    onPressed: () => _submit(buttonContext),
                  );
                },
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _pickLogo() async {
    try {
      final file = await _pickGalleryImage();
      if (file == null || !mounted) return;
      final bytes = await file.readAsBytes();
      if (!mounted) return;
      setState(() {
        _pickedLogoBytes = bytes;
        _pickedLogoPath = file.path;
        _pickedLogoName = file.name;
      });
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('تعذر فتح الاستوديو')));
    }
  }

  Future<XFile?> _pickGalleryImage() async {
    try {
      return await _pickCompressedImage(usePhotoPicker: true);
    } on PlatformException catch (error) {
      if (error.code == 'already_active') rethrow;
      return _pickCompressedImage(usePhotoPicker: false);
    }
  }

  Future<XFile?> _pickCompressedImage({required bool usePhotoPicker}) {
    final implementation = ImagePickerPlatform.instance;
    if (implementation is ImagePickerAndroid) {
      implementation.useAndroidPhotoPicker = usePhotoPicker;
    }
    return ImagePicker().pickImage(
      source: ImageSource.gallery,
      maxWidth: _logoMaxEdge,
      imageQuality: _logoQuality,
    );
  }

  void _clearLogo() {
    setState(() {
      _storedLogoUrl = null;
      _pickedLogoBytes = null;
      _pickedLogoPath = null;
      _pickedLogoName = null;
    });
  }

  Future<void> _submit(BuildContext context) async {
    if (!_formKey.currentState!.validate() || _saving) return;
    if (_minutes(_opensAt) >= _minutes(_closesAt)) {
      _showMessage(context, 'وقت الفتح يجب أن يسبق وقت الإغلاق');
      return;
    }
    setState(() => _saving = true);
    try {
      final cubit = context.read<InstitutionsAdminCubit>();
      final logoUrl = await _logoForSubmit(cubit);
      if (!context.mounted) return;
      if (_pickedLogoPath != null && logoUrl == null) {
        _showCubitFailure(context, cubit);
        return;
      }
      final payload = _institutionPayload(logoUrl);
      if (_isEdit) {
        await _saveEdit(context, cubit, payload);
        return;
      }
      await _saveCreate(context, cubit, payload);
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<String?> _logoForSubmit(InstitutionsAdminCubit cubit) async {
    final path = _pickedLogoPath;
    if (path == null) return _storedLogoUrl;
    return cubit.uploadLogo(path, _pickedLogoName ?? 'logo.jpg');
  }

  Map<String, dynamic> _institutionPayload(String? logoUrl) {
    final description = _descriptionController.text.trim();
    return {
      'name': _nameController.text.trim(),
      'address': _addressController.text.trim(),
      'category': _category,
      'opens_at': '${_formatClock(_opensAt)}:00',
      'closes_at': '${_formatClock(_closesAt)}:00',
      'description': description.isEmpty ? null : description,
      'logo_url': logoUrl,
      'accent_color': _accentColor,
    };
  }

  Future<void> _saveEdit(
    BuildContext context,
    InstitutionsAdminCubit cubit,
    Map<String, dynamic> payload,
  ) async {
    payload['is_active'] = _isActive;
    final success = await cubit.update(
      widget.institution!['id'] as int,
      payload,
    );
    if (!context.mounted) return;
    setState(() => _saving = false);
    if (success) {
      context.pop(true);
      return;
    }
    _showCubitFailure(context, cubit);
  }

  Future<void> _saveCreate(
    BuildContext context,
    InstitutionsAdminCubit cubit,
    Map<String, dynamic> payload,
  ) async {
    payload.addAll({
      'admin_full_name': _adminNameController.text.trim(),
      'admin_phone': _adminPhoneController.text.trim(),
    });
    final created = await cubit.create(payload);
    if (!context.mounted) return;
    setState(() => _saving = false);
    if (created == null) {
      _showCubitFailure(context, cubit);
      return;
    }
    final password = created['generated_password'] as String?;
    if (password != null) await _showGeneratedPassword(context, password);
    if (context.mounted) context.pop(true);
  }

  void _showCubitFailure(BuildContext context, InstitutionsAdminCubit cubit) {
    final state = cubit.state;
    final message = state is InstitutionsAdminFailure
        ? state.message
        : 'تعذر حفظ المؤسسة';
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }

  Widget _hoursFields() {
    return Row(
      children: [
        Expanded(
          child: _TimeField(
            label: 'وقت الفتح',
            value: _formatPeriod(_opensAt),
            onTap: () => _pickHour(isOpening: true),
          ),
        ),
        const SizedBox(width: AppSpacing.md),
        Expanded(
          child: _TimeField(
            label: 'وقت الإغلاق',
            value: _formatPeriod(_closesAt),
            onTap: () => _pickHour(isOpening: false),
          ),
        ),
      ],
    );
  }

  Future<void> _pickHour({required bool isOpening}) async {
    final picked = await showTimePicker(
      context: context,
      initialTime: isOpening ? _opensAt : _closesAt,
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
        _opensAt = picked;
      } else {
        _closesAt = picked;
      }
    });
  }

  TimeOfDay _clockOf(Object? value, int fallbackHour) {
    final raw = value as String? ?? '';
    final parts = raw.split(':');
    final hour = parts.isNotEmpty ? int.tryParse(parts[0]) : null;
    final minute = parts.length > 1 ? int.tryParse(parts[1]) : null;
    return TimeOfDay(hour: hour ?? fallbackHour, minute: minute ?? 0);
  }

  String _formatClock(TimeOfDay time) {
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

  void _showMessage(BuildContext context, String message) {
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }

  Future<void> _showGeneratedPassword(BuildContext context, String password) {
    return showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (dialogContext) => AlertDialog(
        title: const Text('كلمة مرور المدير'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('انسخها الآن. لن تُعرض مرة أخرى.'),
            const SizedBox(height: AppSpacing.sm),
            SelectableText(
              password,
              style: Theme.of(dialogContext).textTheme.titleLarge,
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () async {
              await Clipboard.setData(ClipboardData(text: password));
              if (!dialogContext.mounted) return;
              ScaffoldMessenger.of(dialogContext).showSnackBar(
                const SnackBar(content: Text('تم نسخ كلمة المرور')),
              );
            },
            child: const Text('نسخ'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('تم'),
          ),
        ],
      ),
    );
  }
}

class _InstitutionSearch extends StatefulWidget {
  const _InstitutionSearch();

  @override
  State<_InstitutionSearch> createState() => _InstitutionSearchState();
}

class _InstitutionSearchState extends State<_InstitutionSearch> {
  final _controller = TextEditingController();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsetsDirectional.fromSTEB(
        AppSpacing.md,
        AppSpacing.md,
        AppSpacing.md,
        0,
      ),
      child: AppTextField(
        controller: _controller,
        label: 'بحث',
        hint: 'اسم المؤسسة',
        textInputAction: TextInputAction.search,
        prefixIcon: const Icon(Icons.search),
        onSubmitted: (value) =>
            context.read<InstitutionsAdminCubit>().load(search: value.trim()),
      ),
    );
  }
}

class _InstitutionAdminTile extends StatelessWidget {
  const _InstitutionAdminTile({required this.item});

  final Map<String, dynamic> item;

  @override
  Widget build(BuildContext context) {
    final category = item['category'] as String? ?? 'government';
    final isActive = item['is_active'] as bool? ?? true;
    final scheme = Theme.of(context).colorScheme;
    final colors = context.qmsColors;
    final accent =
        InstitutionAccent.tryParse(item['accent_color'] as String?) ??
        InstitutionAccent.forCategory(category);

    return Material(
      color: scheme.surfaceContainerLow,
      shape: RoundedRectangleBorder(
        side: BorderSide(color: accent.withValues(alpha: 0.55)),
        borderRadius: BorderRadius.circular(AppSpacing.sm),
      ),
      child: ListTile(
        title: Text(item['name'] as String),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '${InstitutionAccent.categoryLabel(category)} • ${item['address'] ?? ''}',
            ),
            const SizedBox(height: AppSpacing.xs),
            StatusBadge(
              label: isActive ? 'نشطة' : 'موقوفة',
              background: isActive ? colors.success : scheme.error,
              foreground: isActive ? colors.onSuccess : scheme.onError,
            ),
          ],
        ),
        trailing: _InstitutionMenu(item: item, isActive: isActive),
      ),
    );
  }
}

class _InstitutionMenu extends StatelessWidget {
  const _InstitutionMenu({required this.item, required this.isActive});

  final Map<String, dynamic> item;
  final bool isActive;

  @override
  Widget build(BuildContext context) {
    return PopupMenuButton<String>(
      onSelected: (value) => _onSelected(context, value),
      itemBuilder: (_) => [
        const PopupMenuItem(value: 'edit', child: Text('تعديل')),
        PopupMenuItem(
          value: 'status',
          child: Text(isActive ? 'إيقاف' : 'تفعيل'),
        ),
        const PopupMenuItem(value: 'delete', child: Text('حذف')),
      ],
    );
  }

  Future<void> _onSelected(BuildContext context, String value) async {
    final cubit = context.read<InstitutionsAdminCubit>();
    final id = item['id'] as int;
    if (value == 'edit') {
      final updated = await context.push<bool>(
        '/admin/institutions/$id/edit',
        extra: item,
      );
      if (updated == true && context.mounted) cubit.load();
      return;
    }
    if (value == 'status') {
      await cubit.update(id, {'is_active': !isActive});
      return;
    }
    final confirmed = await _confirmDelete(context);
    if (confirmed && context.mounted) await cubit.delete(id);
  }

  Future<bool> _confirmDelete(BuildContext context) async {
    return await showDialog<bool>(
          context: context,
          builder: (context) => AlertDialog(
            title: const Text('حذف المؤسسة'),
            content: const Text('هل أنت متأكد؟ لا يمكن التراجع.'),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context, false),
                child: const Text('إلغاء'),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(context, true),
                child: const Text('حذف'),
              ),
            ],
          ),
        ) ??
        false;
  }
}

class _TimeField extends StatelessWidget {
  const _TimeField({
    required this.label,
    required this.value,
    required this.onTap,
  });

  final String label;
  final String value;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: InputDecorator(
        decoration: InputDecoration(
          labelText: label,
          suffixIcon: const Icon(Icons.schedule_outlined),
        ),
        child: Text(value),
      ),
    );
  }
}

class _LogoPicker extends StatelessWidget {
  const _LogoPicker({
    required this.storedLogoUrl,
    required this.pickedBytes,
    required this.onPick,
    required this.onClear,
  });

  final String? storedLogoUrl;
  final Uint8List? pickedBytes;
  final VoidCallback onPick;
  final VoidCallback onClear;

  static const double _previewSize = 88;

  bool get _hasLogo {
    if (pickedBytes != null) return true;
    return storedLogoUrl != null && storedLogoUrl!.isNotEmpty;
  }

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        _preview(context),
        const SizedBox(width: AppSpacing.md),
        Expanded(child: _actions(context)),
      ],
    );
  }

  Widget _preview(BuildContext context) {
    final accent = Theme.of(context).colorScheme.primary;
    return ClipRRect(
      borderRadius: BorderRadius.circular(AppRadius.md),
      child: ColoredBox(
        color: accent.withValues(alpha: 0.12),
        child: SizedBox(
          width: _previewSize,
          height: _previewSize,
          child: _image(accent),
        ),
      ),
    );
  }

  Widget _image(Color accent) {
    final bytes = pickedBytes;
    if (bytes != null) return Image.memory(bytes, fit: BoxFit.cover);
    final url = ApiConfig.resolveMediaUrl(storedLogoUrl);
    if (url == null) return Icon(Icons.image_outlined, color: accent);
    return CachedNetworkImage(
      imageUrl: url,
      fit: BoxFit.cover,
      errorWidget: (_, __, ___) =>
          Icon(Icons.broken_image_outlined, color: accent),
    );
  }

  Widget _actions(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('شعار المؤسسة', style: Theme.of(context).textTheme.titleSmall),
        TextButton.icon(
          onPressed: onPick,
          icon: const Icon(Icons.photo_library_outlined),
          label: const Text('اختيار من الاستوديو'),
        ),
        if (_hasLogo)
          TextButton.icon(
            onPressed: onClear,
            icon: const Icon(Icons.delete_outline),
            label: const Text('إزالة الشعار'),
          ),
      ],
    );
  }
}

class _AccentPalette extends StatelessWidget {
  const _AccentPalette({required this.selected, required this.onSelected});

  final String? selected;
  final ValueChanged<String> onSelected;

  @override
  Widget build(BuildContext context) {
    final current = selected?.toUpperCase();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('لون المؤسسة', style: Theme.of(context).textTheme.titleSmall),
        const SizedBox(height: AppSpacing.sm),
        Wrap(
          spacing: AppSpacing.sm,
          runSpacing: AppSpacing.sm,
          children: [
            for (final color in InstitutionAccent.basicColors)
              _AccentSwatch(
                hex: color.hex,
                label: color.label,
                selected: current == color.hex,
                onTap: () => onSelected(color.hex),
              ),
          ],
        ),
      ],
    );
  }
}

class _AccentSwatch extends StatelessWidget {
  const _AccentSwatch({
    required this.hex,
    required this.label,
    required this.selected,
    required this.onTap,
  });

  final String hex;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  static const double _size = 36;
  static const double _selectedBorder = 3;

  @override
  Widget build(BuildContext context) {
    final color =
        InstitutionAccent.tryParse(hex) ??
        Theme.of(context).colorScheme.primary;
    return Tooltip(
      message: label,
      child: Semantics(
        button: true,
        selected: selected,
        label: label,
        child: InkWell(
          onTap: onTap,
          customBorder: const CircleBorder(),
          child: AnimatedContainer(
            duration: AppMotion.press,
            width: _size,
            height: _size,
            decoration: BoxDecoration(
              color: color,
              shape: BoxShape.circle,
              border: Border.all(
                color: selected
                    ? Theme.of(context).colorScheme.onSurface
                    : Colors.transparent,
                width: selected ? _selectedBorder : 0,
              ),
            ),
          ),
        ),
      ),
    );
  }
}
