import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_surfaces.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../../../institutions/data/datasources/institution_remote_datasource.dart';
import '../../../institutions/data/models/institution_model.dart';

class StaffServicesPage extends StatefulWidget {
  const StaffServicesPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  State<StaffServicesPage> createState() => _StaffServicesPageState();
}

class _StaffServicesPageState extends State<StaffServicesPage> {
  List<ServiceTypeModel> _services = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final services = await sl<InstitutionRemoteDataSource>().getServiceTypes(
        widget.institutionId,
      );
      setState(() {
        _services = services;
        _loading = false;
      });
    } on ServerException catch (error) {
      setState(() {
        _error = error.message;
        _loading = false;
      });
    } on NetworkException catch (error) {
      setState(() {
        _error = error.message;
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('اختر الخدمة')),
      body: _body(context),
    );
  }

  Widget _body(BuildContext context) {
    if (_loading) return const SkeletonLoader();
    if (_error != null) {
      return ErrorState(message: _error!, onRetry: _load);
    }
    if (_services.isEmpty) {
      return const EmptyState(
        title: 'لا توجد خدمات',
        message: 'لم تُسند إليك خدمة بعد',
        icon: Icons.desk_outlined,
      );
    }
    return ListView.separated(
      clipBehavior: Clip.none,
      padding: const EdgeInsets.all(AppSpacing.md),
      itemCount: _services.length,
      separatorBuilder: (_, __) => const SizedBox(height: AppSpacing.sm),
      itemBuilder: (context, index) {
        final service = _services[index];
        final scheme = Theme.of(context).colorScheme;
        return Entrance(
          index: index,
          child: Material(
            color: scheme.surfaceContainerLow,
            shape: AppSurfaces.tileShape(scheme),
            clipBehavior: Clip.antiAlias,
            child: ListTile(
              title: Text(service.name),
              subtitle: Text('${service.waitingCount} منتظر'),
              trailing: Icon(
                Icons.chevron_left,
                color: scheme.onSurfaceVariant,
              ),
              onTap: () => context.push(
                '/staff/console/${service.id}',
                extra: service.name,
              ),
            ),
          ),
        );
      },
    );
  }
}
