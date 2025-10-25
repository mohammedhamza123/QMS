import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_surfaces.dart';
import '../../../../core/widgets/dourak_mark.dart';
import '../../../../core/widgets/app_button.dart';
import '../../../../core/widgets/app_text_field.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/soft_backdrop.dart';
import '../bloc/auth_bloc.dart';
import '../bloc/auth_event.dart';
import '../bloc/auth_state.dart';

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  static const int _minPasswordLength = 6;
  static final RegExp _phonePattern = RegExp(r'^09\d{8}$');

  final _phoneController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _obscurePassword = true;
  String? _error;

  @override
  void dispose() {
    _phoneController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  void _submit() {
    final problem = _validate();
    if (problem != null) {
      setState(() => _error = problem);
      return;
    }
    setState(() => _error = null);
    context.read<AuthBloc>().add(
      AuthLoginSubmitted(
        phone: _phoneController.text.trim(),
        password: _passwordController.text,
      ),
    );
  }

  String? _validate() {
    final phone = _phoneController.text.trim();
    if (!_phonePattern.hasMatch(phone)) {
      return 'رقم الهاتف يجب أن يكون بصيغة 09XXXXXXXX';
    }
    if (_passwordController.text.length < _minPasswordLength) {
      return 'كلمة المرور يجب أن تكون 6 أحرف على الأقل';
    }
    return null;
  }

  void _onAuth(BuildContext context, AuthState state) {
    if (state is AuthFailureState) {
      setState(() => _error = state.message);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SoftBackdrop(
        child: SafeArea(
          child: BlocConsumer<AuthBloc, AuthState>(
            listener: _onAuth,
            builder: (context, state) {
              return _LoginForm(
                phoneController: _phoneController,
                passwordController: _passwordController,
                obscurePassword: _obscurePassword,
                isLoading: state is AuthLoading,
                error: _error,
                onTogglePassword: () =>
                    setState(() => _obscurePassword = !_obscurePassword),
                onSubmit: _submit,
              );
            },
          ),
        ),
      ),
    );
  }
}

class _LoginForm extends StatelessWidget {
  const _LoginForm({
    required this.phoneController,
    required this.passwordController,
    required this.obscurePassword,
    required this.isLoading,
    required this.onTogglePassword,
    required this.onSubmit,
    this.error,
  });

  final TextEditingController phoneController;
  final TextEditingController passwordController;
  final bool obscurePassword;
  final bool isLoading;
  final String? error;
  final VoidCallback onTogglePassword;
  final VoidCallback onSubmit;

  @override
  Widget build(BuildContext context) {
    return ListView(
      keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.lg,
        AppSpacing.xxl,
        AppSpacing.lg,
        AppSpacing.xl,
      ),
      children: [
        const Entrance(child: Center(child: DourakMark())),
        const SizedBox(height: AppSpacing.lg),
        const Entrance(index: 1, child: _AuthHeading()),
        const SizedBox(height: AppSpacing.xl),
        Entrance(index: 2, child: _formCard(context)),
        const SizedBox(height: AppSpacing.md),
        Entrance(index: 3, child: _registerLink(context)),
      ],
    );
  }

  Widget _formCard(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DecoratedBox(
      decoration: AppSurfaces.card(scheme),
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _phoneField(),
            const SizedBox(height: AppSpacing.md),
            _passwordField(),
            if (error != null) ...[
              const SizedBox(height: AppSpacing.sm),
              Text(
                error!,
                style: Theme.of(
                  context,
                ).textTheme.bodySmall?.copyWith(color: scheme.error),
              ),
            ],
            const SizedBox(height: AppSpacing.lg),
            AppButton(
              label: 'دخول',
              isLoading: isLoading,
              onPressed: isLoading ? null : onSubmit,
            ),
          ],
        ),
      ),
    );
  }

  Widget _phoneField() {
    return AppTextField(
      controller: phoneController,
      label: 'رقم الهاتف',
      hint: '09XXXXXXXX',
      keyboardType: TextInputType.phone,
      textInputAction: TextInputAction.next,
      prefixIcon: const Icon(Icons.phone_outlined),
    );
  }

  Widget _passwordField() {
    return AppTextField(
      controller: passwordController,
      label: 'كلمة المرور',
      obscureText: obscurePassword,
      textInputAction: TextInputAction.done,
      onSubmitted: (_) => onSubmit(),
      prefixIcon: const Icon(Icons.lock_outline),
      suffix: IconButton(
        tooltip: obscurePassword ? 'إظهار كلمة المرور' : 'إخفاء كلمة المرور',
        icon: Icon(
          obscurePassword
              ? Icons.visibility_outlined
              : Icons.visibility_off_outlined,
        ),
        onPressed: onTogglePassword,
      ),
    );
  }

  Widget _registerLink(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Text('ليس لديك حساب؟', style: Theme.of(context).textTheme.bodyMedium),
        TextButton(
          onPressed: isLoading ? null : () => context.push('/register'),
          child: const Text('إنشاء حساب'),
        ),
      ],
    );
  }
}

class _AuthHeading extends StatelessWidget {
  const _AuthHeading();

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final textTheme = Theme.of(context).textTheme;
    return Column(
      children: [
        Text(
          'دورك',
          style: textTheme.displaySmall,
          textAlign: TextAlign.center,
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(
          'وقتك أثمن',
          style: textTheme.titleMedium?.copyWith(color: scheme.secondary),
          textAlign: TextAlign.center,
        ),
      ],
    );
  }
}
