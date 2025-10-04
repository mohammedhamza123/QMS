String roleLabel(String role) {
  return switch (role) {
    'citizen' => 'مواطن',
    'staff' => 'موظف',
    'institution_admin' => 'مدير مؤسسة',
    'system_admin' => 'إدارة مركزية',
    _ => role,
  };
}
