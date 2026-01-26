import 'package:flutter/material.dart';

import '../../../../core/di/injection.dart';
import '../../../auth/data/repositories/auth_repository_impl.dart';
import '../pages/public_display_page.dart';

class PublicDisplayRoute extends StatefulWidget {
  const PublicDisplayRoute({
    super.key,
    required this.serviceTypeId,
    this.serviceName,
    this.institutionName,
  });

  final int serviceTypeId;
  final String? serviceName;
  final String? institutionName;

  @override
  State<PublicDisplayRoute> createState() => _PublicDisplayRouteState();
}

class _PublicDisplayRouteState extends State<PublicDisplayRoute> {
  String? _token;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadToken();
  }

  Future<void> _loadToken() async {
    final token = await sl<AuthRepositoryImpl>().readAccessToken();
    if (!mounted) return;
    setState(() {
      _token = token;
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    if (_token == null) {
      return Scaffold(
        body: Center(
          child: Text(
            'يلزم تسجيل الدخول لعرض الشاشة',
            style: Theme.of(context).textTheme.bodyLarge,
          ),
        ),
      );
    }
    return PublicDisplayPage(
      serviceTypeId: widget.serviceTypeId,
      serviceName: widget.serviceName ?? 'الخدمة',
      institutionName: widget.institutionName ?? 'المؤسسة',
      accessToken: _token!,
    );
  }
}
