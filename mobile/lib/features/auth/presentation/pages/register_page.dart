import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_button.dart';
import '../../../../core/widgets/app_text_field.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/soft_backdrop.dart';
import '../bloc/auth_bloc.dart';
import '../bloc/auth_event.dart';
import '../bloc/auth_state.dart';

class RegisterPage extends StatefulWidget {
  const RegisterPage({super.key});

  @override
  State<RegisterPage> createState() => _RegisterPageState();
}

class _RegisterPageState extends State<RegisterPage> {
  static const int _minNameLength = 3;
  static const int _minPasswordLength = 6;
  static final RegExp _phonePattern = RegExp(r'^09\d{8}$');

  final _nameController = TextEditingController();
  final _phoneController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _obscurePassword = true;
  String? _error;

  @override
  void dispose() {
    _nameController.dispose();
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
      AuthRegisterSubmitted(
        fullName: _nameController.text.trim(),
        phone: _phoneController.text.trim(),
        password: _passwordController.text,
      ),
    );
  }

  String? _validate() {
    if (_nameController.text.trim().length < _minNameLength) {
      return 'الاسم يجب أن يكون 3 أحرف على الأقل';
    }
    if (!_phonePattern.hasMatch(_phoneController.text.trim())) {
      return 'رقم الهاتف يجب أن يكون بصيغة 09XXXXXXXX';
    }
    if (_passwordController.text.length < _minPasswordLength) {
      return 'كلمة المرور يجب أن تكون 6 أحرف على الأقل';
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('إنشاء حساب'),
          backgroundColor: Colors.transparent,
        ),
        body: SoftBackdrop(
          child: BlocConsumer<AuthBloc, AuthState>(
            listener: (context, state) {
              if (state is AuthFailureState) {
                setState(() => _error = state.message);
              }
            },
            builder: (context, state) {
              final isLoading = state is AuthLoading;
              return ListView(
                keyboardDismissBehavior:
                    ScrollViewKeyboardDismissBehavior.onDrag,
                padding: const EdgeInsets.all(AppSpacing.lg),
                children: [
                  Entrance(
                    child: AppTextField(
                      controller: _nameController,
                      label: 'الاسم الكامل',
                      textInputAction: TextInputAction.next,
                      prefixIcon: const Icon(Icons.person_outline),
                    ),
                  ),
                  const SizedBox(height: AppSpacing.md),
                  Entrance(
                    index: 1,
                    child: AppTextField(
                      controller: _phoneController,
                      label: 'رقم الهاتف',
                      hint: '09XXXXXXXX',
                      keyboardType: TextInputType.phone,
                      textInputAction: TextInputAction.next,
                      prefixIcon: const Icon(Icons.phone_outlined),
                    ),
                  ),
                  const SizedBox(height: AppSpacing.md),
                  Entrance(
                    index: 2,
                    child: AppTextField(
                      controller: _passwordController,
                      label: 'كلمة المرور',
                      obscureText: _obscurePassword,
                      textInputAction: TextInputAction.done,
                      onSubmitted: (_) => _submit(),
                      prefixIcon: const Icon(Icons.lock_outline),
                      suffix: IconButton(
                        tooltip: _obscurePassword
                            ? 'إظهار كلمة المرور'
                            : 'إخفاء كلمة المرور',
                        icon: Icon(
                          _obscurePassword
                              ? Icons.visibility_outlined
                              : Icons.visibility_off_outlined,
                        ),
                        onPressed: () => setState(
                          () => _obscurePassword = !_obscurePassword,
                        ),
                      ),
                    ),
                  ),
                  if (_error != null) ...[
                    const SizedBox(height: AppSpacing.sm),
                    Text(
                      _error!,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: Theme.of(context).colorScheme.error,
                      ),
                    ),
                  ],
                  const SizedBox(height: AppSpacing.lg),
                  Entrance(
                    index: 3,
                    child: AppButton(
                      label: 'تسجيل',
                      isLoading: isLoading,
                      onPressed: _submit,
                    ),
                  ),
                  Entrance(
                    index: 4,
                    child: AppButton(
                      label: 'لديك حساب؟ سجّل الدخول',
                      variant: AppButtonVariant.text,
                      onPressed: isLoading ? null : () => context.pop(),
                    ),
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}
