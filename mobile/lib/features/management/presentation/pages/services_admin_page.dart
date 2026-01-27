import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_surfaces.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/soft_card.dart';
import '../../../institutions/domain/usecases/get_institutions.dart';
import '../../../institutions/presentation/bloc/service_type_cubit.dart';
import '../cubit/management_cubits.dart';

class ServicesAdminPage extends StatelessWidget {
  const ServicesAdminPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  Widget build(BuildContext context) {
    return MultiBlocProvider(
      providers: [
        BlocProvider(
          create: (_) =>
              ServiceTypeCubit(sl<GetServiceTypes>())..load(institutionId),
        ),
        BlocProvider(create: (_) => sl<ServicesAdminCubit>()),
      ],
      child: Scaffold(
        appBar: AppBar(title: const Text('إدارة الخدمات')),
        floatingActionButton: Builder(
          builder: (buttonContext) {
            return FloatingActionButton.extended(
              onPressed: () => _showServiceForm(buttonContext),
              icon: const Icon(Icons.add),
              label: const Text('خدمة جديدة'),
            );
          },
        ),
        body: BlocConsumer<ServicesAdminCubit, ServicesAdminState>(
          listener: (context, state) {
            if (state is ServicesAdminSuccess) {
              ScaffoldMessenger.of(
                context,
              ).showSnackBar(SnackBar(content: Text(state.message)));
              context.read<ServiceTypeCubit>().load(institutionId);
            }
            if (state is ServicesAdminFailure) {
              ScaffoldMessenger.of(
                context,
              ).showSnackBar(SnackBar(content: Text(state.message)));
            }
          },
          builder: (context, adminState) {
            return BlocBuilder<ServiceTypeCubit, ServiceTypeState>(
              builder: (context, state) {
                if (state is ServiceTypeLoading) {
                  return const Center(child: CircularProgressIndicator());
                }
                if (state is ServiceTypeFailure) {
                  return Center(child: Text(state.message));
                }
                if (state is ServiceTypeLoaded) {
                  return ListView.separated(
                    clipBehavior: Clip.none,
                    padding: const EdgeInsets.all(AppSpacing.md),
                    itemCount: state.serviceTypes.length,
                    separatorBuilder: (_, __) =>
                        const SizedBox(height: AppSpacing.sm),
                    itemBuilder: (context, index) {
                      final service = state.serviceTypes[index];
                      final scheme = Theme.of(context).colorScheme;
                      return Entrance(
                        index: index,
                        child: Material(
                          color: scheme.surfaceContainerLow,
                          shape: AppSurfaces.tileShape(scheme),
                          clipBehavior: Clip.antiAlias,
                          child: ListTile(
                            title: Text(service.name),
                            subtitle: Text(
                              '${service.defaultServiceMinutes} د • '
                              '${service.waitingCount} منتظر • '
                              '${_queueStateLabel(service.queueState)}'
                              '${service.capacity == null ? '' : ' • سعة ${service.capacity}'}',
                            ),
                            trailing: Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                IconButton(
                                  icon: const Icon(Icons.edit_outlined),
                                  onPressed: () => _showServiceForm(
                                    context,
                                    serviceId: service.id,
                                    name: service.name,
                                    description: service.description,
                                    minutes: service.defaultServiceMinutes,
                                    queueState: service.queueState,
                                    capacity: service.capacity,
                                  ),
                                ),
                                IconButton(
                                  icon: const Icon(Icons.delete_outline),
                                  onPressed: () async {
                                    await context
                                        .read<ServicesAdminCubit>()
                                        .delete(institutionId, service.id);
                                    if (context.mounted) {
                                      context.read<ServiceTypeCubit>().load(
                                        institutionId,
                                      );
                                    }
                                  },
                                ),
                              ],
                            ),
                          ),
                        ),
                      );
                    },
                  );
                }
                return const SizedBox.shrink();
              },
            );
          },
        ),
      ),
    );
  }

  Future<void> _showServiceForm(
    BuildContext context, {
    int? serviceId,
    String name = '',
    String? description,
    int minutes = 10,
    String queueState = 'open',
    int? capacity,
  }) async {
    final nameController = TextEditingController(text: name);
    final descriptionController = TextEditingController(
      text: description ?? '',
    );
    final minutesController = TextEditingController(text: '$minutes');
    final capacityController = TextEditingController(
      text: capacity == null ? '' : '$capacity',
    );
    var selectedState = queueState;

    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (sheetContext) {
        return StatefulBuilder(
          builder: (sheetContext, setSheetState) {
            return Padding(
              padding: EdgeInsets.only(
                left: AppSpacing.lg,
                right: AppSpacing.lg,
                top: AppSpacing.lg,
                bottom:
                    MediaQuery.of(sheetContext).viewInsets.bottom +
                    AppSpacing.lg,
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    serviceId == null ? 'إضافة خدمة' : 'تعديل خدمة',
                    style: Theme.of(sheetContext).textTheme.titleMedium,
                  ),
                  const SizedBox(height: AppSpacing.md),
                  TextField(
                    controller: nameController,
                    decoration: const InputDecoration(labelText: 'اسم الخدمة'),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  TextField(
                    controller: descriptionController,
                    decoration: const InputDecoration(labelText: 'الوصف'),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  TextField(
                    controller: minutesController,
                    keyboardType: TextInputType.number,
                    decoration: const InputDecoration(
                      labelText: 'مدة الخدمة (دقيقة)',
                    ),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  TextField(
                    controller: capacityController,
                    keyboardType: TextInputType.number,
                    decoration: const InputDecoration(
                      labelText: 'السعة القصوى للمنتظرين',
                      hintText: 'فارغ يعني بلا حد',
                    ),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  SegmentedButton<String>(
                    segments: const [
                      ButtonSegment(value: 'open', label: Text('مفتوح')),
                      ButtonSegment(value: 'paused', label: Text('متوقف')),
                      ButtonSegment(value: 'closed', label: Text('مغلق')),
                    ],
                    selected: {selectedState},
                    onSelectionChanged: (value) {
                      setSheetState(() => selectedState = value.first);
                    },
                  ),
                  const SizedBox(height: AppSpacing.lg),
                  FilledButton(
                    onPressed: () => _saveService(
                      context,
                      sheetContext,
                      serviceId: serviceId,
                      name: nameController.text.trim(),
                      description: descriptionController.text.trim(),
                      minutesText: minutesController.text.trim(),
                      capacityText: capacityController.text.trim(),
                      queueState: selectedState,
                    ),
                    child: const Text('حفظ'),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }

  Future<void> _saveService(
    BuildContext context,
    BuildContext sheetContext, {
    required int? serviceId,
    required String name,
    required String description,
    required String minutesText,
    required String capacityText,
    required String queueState,
  }) async {
    final cubit = context.read<ServicesAdminCubit>();
    final payload = {
      'name': name,
      'description': description,
      'default_service_minutes': int.tryParse(minutesText) ?? 10,
      'queue_state': queueState,
      'capacity': int.tryParse(capacityText),
    };
    final success = serviceId == null
        ? await cubit.create(institutionId, payload)
        : await cubit.update(institutionId, serviceId, payload);
    if (success && sheetContext.mounted) Navigator.pop(sheetContext);
  }
}

String _queueStateLabel(String queueState) {
  return switch (queueState) {
    'paused' => 'متوقف',
    'closed' => 'مغلق',
    _ => 'مفتوح',
  };
}

class SystemMonitorPage extends StatelessWidget {
  const SystemMonitorPage({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => sl<SystemMonitorCubit>()..load(),
      child: Scaffold(
        appBar: AppBar(
          title: const Text('مراقبة الاتصالات'),
          actions: [
            IconButton(
              icon: const Icon(Icons.refresh),
              onPressed: () => context.read<SystemMonitorCubit>().load(),
            ),
          ],
        ),
        body: BlocBuilder<SystemMonitorCubit, SystemMonitorState>(
          builder: (context, state) {
            if (state is SystemMonitorLoading) {
              return const Center(child: CircularProgressIndicator());
            }
            if (state is SystemMonitorFailure) {
              return Center(child: Text(state.message));
            }
            if (state is SystemMonitorLoaded) {
              return Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _MonitorCard(
                      label: 'اتصالات WebSocket نشطة',
                      value: '${state.data['total_connections'] ?? 0}',
                    ),
                    const SizedBox(height: AppSpacing.md),
                    _MonitorCard(
                      label: 'خدمات مُراقَبة',
                      value: '${state.data['subscribed_service_types'] ?? 0}',
                    ),
                  ],
                ),
              );
            }
            return const SizedBox.shrink();
          },
        ),
      ),
    );
  }
}

class _MonitorCard extends StatelessWidget {
  const _MonitorCard({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return SoftCard(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(value, style: Theme.of(context).textTheme.displaySmall),
          Text(label, style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    );
  }
}
