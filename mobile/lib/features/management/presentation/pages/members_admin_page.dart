import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_surfaces.dart';
import '../../../../core/widgets/entrance.dart';
import '../cubit/management_cubits.dart';

class MembersAdminPage extends StatefulWidget {
  const MembersAdminPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  State<MembersAdminPage> createState() => _MembersAdminPageState();
}

class _MembersAdminPageState extends State<MembersAdminPage> {
  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<MembersAdminCubit>()..load(widget.institutionId),
      child: Scaffold(
        appBar: AppBar(title: const Text('إدارة الموظفين')),
        floatingActionButton: Builder(
          builder: (buttonContext) {
            return FloatingActionButton.extended(
              onPressed: () => _showMemberForm(buttonContext),
              icon: const Icon(Icons.person_add_outlined),
              label: const Text('موظف جديد'),
            );
          },
        ),
        body: BlocBuilder<MembersAdminCubit, MembersAdminState>(
          builder: (context, state) {
            if (state is MembersAdminLoading) {
              return const Center(child: CircularProgressIndicator());
            }
            if (state is MembersAdminFailure) {
              return Center(child: Text(state.message));
            }
            if (state is MembersAdminLoaded) {
              if (state.members.isEmpty) {
                return const Center(child: Text('لا يوجد موظفون'));
              }
              return ListView.separated(
                clipBehavior: Clip.none,
                padding: const EdgeInsets.all(AppSpacing.md),
                itemCount: state.members.length,
                separatorBuilder: (_, __) =>
                    const SizedBox(height: AppSpacing.sm),
                itemBuilder: (context, index) {
                  final member = state.members[index];
                  final scheme = Theme.of(context).colorScheme;
                  return Entrance(
                    index: index,
                    child: Material(
                      color: scheme.surfaceContainerLow,
                      shape: AppSurfaces.tileShape(scheme),
                      clipBehavior: Clip.antiAlias,
                      child: ListTile(
                        title: Text(member['full_name'] as String),
                        subtitle: Text(
                          '${member['phone']} • ${_roleLabel(member['role'] as String)}',
                        ),
                        trailing: PopupMenuButton<String>(
                          onSelected: (action) {
                            if (action == 'edit') {
                              _showMemberForm(context, member: member);
                            }
                            if (action == 'assign') {
                              _showAssignments(context, member);
                            }
                          },
                          itemBuilder: (context) => [
                            const PopupMenuItem(
                              value: 'edit',
                              child: Text('تعديل'),
                            ),
                            if (member['role'] == 'staff')
                              const PopupMenuItem(
                                value: 'assign',
                                child: Text('تعيين الطوابير'),
                              ),
                          ],
                        ),
                        onTap: () => _showMemberForm(context, member: member),
                      ),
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

  Future<void> _showMemberForm(
    BuildContext context, {
    Map<String, dynamic>? member,
  }) async {
    final nameController = TextEditingController(
      text: member?['full_name'] as String? ?? '',
    );
    final phoneController = TextEditingController(
      text: member?['phone'] as String? ?? '',
    );
    final passwordController = TextEditingController();
    var role = member?['role'] as String? ?? 'staff';
    var isActive = member?['is_active'] as bool? ?? true;

    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (sheetContext) {
        return Padding(
          padding: EdgeInsets.only(
            left: AppSpacing.lg,
            right: AppSpacing.lg,
            top: AppSpacing.lg,
            bottom:
                MediaQuery.of(sheetContext).viewInsets.bottom + AppSpacing.lg,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                member == null ? 'إضافة موظف' : 'تعديل موظف',
                style: Theme.of(sheetContext).textTheme.titleMedium,
              ),
              const SizedBox(height: AppSpacing.md),
              TextField(
                controller: nameController,
                decoration: const InputDecoration(labelText: 'الاسم'),
              ),
              if (member == null) ...[
                const SizedBox(height: AppSpacing.sm),
                TextField(
                  controller: phoneController,
                  decoration: const InputDecoration(labelText: 'الهاتف'),
                ),
                const SizedBox(height: AppSpacing.sm),
                TextField(
                  controller: passwordController,
                  obscureText: true,
                  decoration: const InputDecoration(labelText: 'كلمة المرور'),
                ),
                const SizedBox(height: AppSpacing.sm),
                DropdownButtonFormField<String>(
                  value: role,
                  items: const [
                    DropdownMenuItem(value: 'staff', child: Text('موظف')),
                    DropdownMenuItem(
                      value: 'institution_admin',
                      child: Text('مدير مؤسسة'),
                    ),
                  ],
                  onChanged: (v) => role = v ?? 'staff',
                  decoration: const InputDecoration(labelText: 'الدور'),
                ),
              ],
              if (member != null) ...[
                const SizedBox(height: AppSpacing.sm),
                SwitchListTile(
                  title: const Text('نشط'),
                  value: isActive,
                  onChanged: (v) => isActive = v,
                ),
              ],
              const SizedBox(height: AppSpacing.lg),
              FilledButton(
                onPressed: () async {
                  final cubit = context.read<MembersAdminCubit>();
                  bool success;
                  if (member == null) {
                    success = await cubit.create(widget.institutionId, {
                      'full_name': nameController.text.trim(),
                      'phone': phoneController.text.trim(),
                      'password': passwordController.text,
                      'role': role,
                    });
                  } else {
                    success = await cubit
                        .update(widget.institutionId, member['id'] as int, {
                          'full_name': nameController.text.trim(),
                          'is_active': isActive,
                        });
                  }
                  if (success && sheetContext.mounted) {
                    Navigator.pop(sheetContext);
                  }
                },
                child: const Text('حفظ'),
              ),
            ],
          ),
        );
      },
    );
  }

  Future<void> _showAssignments(
    BuildContext context,
    Map<String, dynamic> member,
  ) async {
    final cubit = context.read<MembersAdminCubit>();
    final loaded = await cubit.loadAssignments(
      widget.institutionId,
      member['id'] as int,
    );
    if (!context.mounted) return;
    if (loaded == null) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('تعذّر تحميل الطوابير')));
      return;
    }
    final selected = loaded.selected.toSet();
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (sheetContext) {
        return StatefulBuilder(
          builder: (sheetContext, setSheetState) {
            return Padding(
              padding: const EdgeInsets.all(AppSpacing.lg),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    'طوابير ${member['full_name']}',
                    style: Theme.of(sheetContext).textTheme.titleMedium,
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  for (final service in loaded.services)
                    CheckboxListTile(
                      value: selected.contains(service['id'] as int),
                      title: Text(service['name'] as String),
                      onChanged: (checked) {
                        setSheetState(() {
                          final id = service['id'] as int;
                          if (checked ?? false) {
                            selected.add(id);
                          } else {
                            selected.remove(id);
                          }
                        });
                      },
                    ),
                  FilledButton(
                    onPressed: () async {
                      final saved = await cubit.saveAssignments(
                        widget.institutionId,
                        member['id'] as int,
                        selected.toList(),
                      );
                      if (saved && sheetContext.mounted)
                        Navigator.pop(sheetContext);
                    },
                    child: const Text('حفظ التعيين'),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }

  String _roleLabel(String role) {
    return switch (role) {
      'staff' => 'موظف',
      'institution_admin' => 'مدير',
      _ => role,
    };
  }
}
