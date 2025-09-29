import 'package:flutter/material.dart';

class QmsScrollBehavior extends MaterialScrollBehavior {
  const QmsScrollBehavior();

  @override
  ScrollPhysics getScrollPhysics(BuildContext context) {
    return const BouncingScrollPhysics(parent: AlwaysScrollableScrollPhysics());
  }
}
