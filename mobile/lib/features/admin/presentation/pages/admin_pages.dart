import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

import '../../../../core/constants/api_constants.dart';
import '../../../../core/di/injection.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_surfaces.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/kpi_card.dart';
import '../../../../core/widgets/qms_page_header.dart';
import '../../../../core/widgets/skeleton_loader.dart';

class AdminReportPage extends StatefulWidget {
  const AdminReportPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  State<AdminReportPage> createState() => _AdminReportPageState();
}

class _AdminReportPageState extends State<AdminReportPage> {
  Map<String, dynamic>? _report;
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadReport();
  }

  Future<void> _loadReport({bool refresh = false}) async {
    if (refresh) {
      setState(() {
        _loading = true;
        _error = null;
      });
    }
    try {
      final response = await sl<DioClient>().getJson(
        ApiConstants.institutionReport(widget.institutionId),
      );
      setState(() {
        _report = response.data;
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
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(body: SafeArea(child: _reportBody())),
    );
  }

  Widget _reportBody() {
    if (_loading) return const SkeletonLoader();
    if (_error != null) {
      return ErrorState(
        message: _error!,
        onRetry: () => _loadReport(refresh: true),
      );
    }
    return _AdminReportBody(report: _report!);
  }
}

class _AdminReportBody extends StatelessWidget {
  const _AdminReportBody({required this.report});

  final Map<String, dynamic> report;

  @override
  Widget build(BuildContext context) {
    final services = report['service_types'] as List<dynamic>? ?? [];

    return CustomScrollView(
      slivers: [
        SliverToBoxAdapter(
          child: QmsPageHeader(
            title: report['institution_name'] as String,
            subtitle: 'تقرير أداء اليوم',
          ),
        ),
        SliverToBoxAdapter(child: _InstitutionKpis(report: report)),
        if (services.isNotEmpty)
          SliverToBoxAdapter(
            child: _CompletedServicesChart(services: services),
          ),
        SliverToBoxAdapter(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(
              AppSpacing.md,
              AppSpacing.lg,
              AppSpacing.md,
              AppSpacing.sm,
            ),
            child: Text(
              'أداء الخدمات',
              style: Theme.of(context).textTheme.titleMedium,
            ),
          ),
        ),
        SliverList(
          delegate: SliverChildBuilderDelegate((context, index) {
            final service = services[index] as Map<String, dynamic>;
            return _ServiceReportRow(service: service);
          }, childCount: services.length),
        ),
      ],
    );
  }
}

class SystemReportPage extends StatefulWidget {
  const SystemReportPage({super.key});

  @override
  State<SystemReportPage> createState() => _SystemReportPageState();
}

class _SystemReportPageState extends State<SystemReportPage> {
  Map<String, dynamic>? _report;
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadReport();
  }

  Future<void> _loadReport() async {
    try {
      final response = await sl<DioClient>().getJson(ApiConstants.systemReport);
      setState(() {
        _report = response.data;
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
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(body: SafeArea(child: _reportBody())),
    );
  }

  Widget _reportBody() {
    if (_loading) return const SkeletonLoader();
    if (_error != null) {
      return ErrorState(message: _error!, onRetry: _loadReport);
    }
    return _SystemReportBody(report: _report!);
  }
}

class _SystemReportBody extends StatelessWidget {
  const _SystemReportBody({required this.report});

  final Map<String, dynamic> report;

  @override
  Widget build(BuildContext context) {
    final institutions = report['institutions'] as List<dynamic>? ?? [];

    return CustomScrollView(
      slivers: [
        const SliverToBoxAdapter(
          child: QmsPageHeader(
            title: 'لوحة الإدارة المركزية',
            subtitle: 'نظرة عامة على أداء المؤسسات',
          ),
        ),
        SliverToBoxAdapter(
          child: Padding(
            padding: const EdgeInsetsDirectional.symmetric(
              horizontal: AppSpacing.md,
            ),
            child: Wrap(
              spacing: AppSpacing.sm,
              runSpacing: AppSpacing.sm,
              children: [
                _ReportKpi(
                  label: 'المؤسسات',
                  value: '${report['total_institutions']}',
                  icon: Icons.domain_outlined,
                ),
                _ReportKpi(
                  label: 'النشطة',
                  value: '${report['active_institutions']}',
                  icon: Icons.check_circle_outline,
                ),
                _ReportKpi(
                  label: 'تذاكر اليوم',
                  value: '${report['total_tickets']}',
                  icon: Icons.confirmation_number_outlined,
                ),
                _ReportKpi(
                  label: 'متوسط الانتظار',
                  value: '${report['average_wait_minutes']} د',
                  icon: Icons.schedule,
                ),
              ],
            ),
          ),
        ),
        SliverToBoxAdapter(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(
              AppSpacing.md,
              AppSpacing.lg,
              AppSpacing.md,
              AppSpacing.sm,
            ),
            child: Text(
              'المؤسسات',
              style: Theme.of(context).textTheme.titleMedium,
            ),
          ),
        ),
        SliverList(
          delegate: SliverChildBuilderDelegate((context, index) {
            final institution = institutions[index] as Map<String, dynamic>;
            return _InstitutionReportRow(institution: institution);
          }, childCount: institutions.length),
        ),
      ],
    );
  }
}

class _ReportKpi extends StatelessWidget {
  const _ReportKpi({
    required this.label,
    required this.value,
    required this.icon,
  });

  final String label;
  final String value;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 168,
      child: KpiCard(label: label, value: value, icon: icon),
    );
  }
}

class _InstitutionKpis extends StatelessWidget {
  const _InstitutionKpis({required this.report});

  final Map<String, dynamic> report;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsetsDirectional.symmetric(horizontal: AppSpacing.md),
      child: Wrap(
        spacing: AppSpacing.sm,
        runSpacing: AppSpacing.sm,
        children: [
          _ReportKpi(
            label: 'منتظرون',
            value: '${report['waiting_tickets'] ?? 0}',
            icon: Icons.hourglass_top_outlined,
          ),
          _ReportKpi(
            label: 'قيد الخدمة',
            value: '${report['serving_tickets'] ?? 0}',
            icon: Icons.support_agent_outlined,
          ),
          _ReportKpi(
            label: 'مخدومون',
            value: '${report['completed_tickets']}',
            icon: Icons.task_alt_outlined,
          ),
          _ReportKpi(
            label: 'متوسط الانتظار',
            value: '${report['average_wait_minutes']} د',
            icon: Icons.schedule_outlined,
          ),
        ],
      ),
    );
  }
}

class _CompletedServicesChart extends StatelessWidget {
  const _CompletedServicesChart({required this.services});

  final List<dynamic> services;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.all(AppSpacing.md),
      child: SizedBox(
        height: 220,
        child: BarChart(
          BarChartData(
            alignment: BarChartAlignment.spaceAround,
            gridData: const FlGridData(show: false),
            borderData: FlBorderData(show: false),
            titlesData: FlTitlesData(
              topTitles: const AxisTitles(
                sideTitles: SideTitles(showTitles: false),
              ),
              rightTitles: const AxisTitles(
                sideTitles: SideTitles(showTitles: false),
              ),
              leftTitles: const AxisTitles(
                sideTitles: SideTitles(showTitles: true, reservedSize: 28),
              ),
              bottomTitles: AxisTitles(
                sideTitles: SideTitles(
                  showTitles: true,
                  getTitlesWidget: (value, meta) => _chartLabel(value),
                ),
              ),
            ),
            barGroups: [
              for (var index = 0; index < services.length; index++)
                BarChartGroupData(
                  x: index,
                  barRods: [
                    BarChartRodData(
                      toY: _completed(services[index]),
                      color: scheme.primary,
                      width: 16,
                      borderRadius: BorderRadius.circular(4),
                    ),
                  ],
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _chartLabel(double value) {
    final index = value.toInt();
    if (index < 0 || index >= services.length) return const SizedBox.shrink();
    final name =
        (services[index] as Map<String, dynamic>)['service_type_name']
            as String;
    final short = name.length <= 8 ? name : name.substring(0, 8);
    return Padding(
      padding: const EdgeInsets.only(top: 6),
      child: Text(short, style: const TextStyle(fontSize: 10)),
    );
  }

  double _completed(dynamic service) {
    final value =
        (service as Map<String, dynamic>)['completed_tickets'] as num? ?? 0;
    return value.toDouble();
  }
}

class _ServiceReportRow extends StatelessWidget {
  const _ServiceReportRow({required this.service});

  final Map<String, dynamic> service;

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.symmetric(
        horizontal: AppSpacing.md,
        vertical: AppSpacing.xs,
      ),
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: AppSurfaces.card(
        Theme.of(context).colorScheme,
        elevated: false,
      ),
      child: Row(
        children: [
          Expanded(
            flex: 3,
            child: Text(
              service['service_type_name'] as String,
              style: Theme.of(context).textTheme.titleSmall,
            ),
          ),
          Expanded(
            child: Text(
              '${service['total_tickets']}',
              style: Theme.of(context).textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
          ),
          Expanded(
            child: Text(
              '${service['completed_tickets']}',
              style: Theme.of(context).textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
          ),
          Expanded(
            child: Text(
              '${service['average_wait_minutes']} د',
              style: Theme.of(context).textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
          ),
        ],
      ),
    );
  }
}

class _InstitutionReportRow extends StatelessWidget {
  const _InstitutionReportRow({required this.institution});

  final Map<String, dynamic> institution;

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.symmetric(
        horizontal: AppSpacing.md,
        vertical: AppSpacing.xs,
      ),
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: AppSurfaces.card(
        Theme.of(context).colorScheme,
        elevated: false,
      ),
      child: Row(
        children: [
          Expanded(
            flex: 3,
            child: Text(
              institution['institution_name'] as String,
              style: Theme.of(context).textTheme.titleSmall,
            ),
          ),
          Expanded(
            child: Text(
              '${institution['total_tickets']}',
              textAlign: TextAlign.center,
            ),
          ),
          Expanded(
            child: Text(
              '${institution['completed_tickets']}',
              textAlign: TextAlign.center,
            ),
          ),
        ],
      ),
    );
  }
}
