import 'package:flutter/material.dart';

/// هوية «دورك»: بترولي، ذهبي، حبر، وورق.
abstract final class AppColors {
  static const Color teal = Color(0xFF0F4C5C);
  static const Color tealLift = Color(0xFF3E8A9A);
  static const Color gold = Color(0xFFF2A541);
  static const Color ink = Color(0xFF12232B);
  static const Color paper = Color(0xFFF7F5EF);
  static const Color card = Color(0xFFFFFFFF);
  static const Color line = Color(0xFFE3DED2);
  static const Color mist = Color(0xFF4A5A62);
  static const Color inkLift = Color(0xFF1B3038);

  static const Color indigoLoom = teal;
  static const Color copperGate = gold;
  static const Color deepMeridian = ink;
  static const Color parchment = paper;
  static const Color stoneMist = paper;
  static const Color divider = line;
  static const Color slateMuted = mist;
  static const Color amberQueue = gold;
  static const Color oliveSignal = Color(0xFF1B7F3A);
  static const Color roseAlert = Color(0xFF9B3D4A);
  static const Color focusRing = tealLift;
  static const Color statusWaiting = gold;
  static const Color statusCalled = teal;
  static const Color statusServed = oliveSignal;
  static const Color statusSkipped = roseAlert;
}
