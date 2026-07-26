import 'package:flutter/material.dart';
import '../core/theme.dart';

enum StampTone { positif, negatif, neutre, attente }

/// Reprend l'esthétique du badge ".cachet" du frontend Vue.js (bordure double,
/// légère rotation, typographie mono) — un même élément signature décliné
/// nativement en Flutter plutôt qu'un badge Material générique.
class StampBadge extends StatelessWidget {
  final String label;
  final StampTone tone;

  const StampBadge({super.key, required this.label, this.tone = StampTone.neutre});

  ({Color fg, Color bg}) get _colors {
    switch (tone) {
      case StampTone.positif:
        return (fg: AppColors.sage, bg: AppColors.sageSoft);
      case StampTone.negatif:
        return (fg: AppColors.clay, bg: AppColors.claySoft);
      case StampTone.attente:
        return (fg: const Color(0xFF92660A), bg: AppColors.amberSoft);
      case StampTone.neutre:
        return (fg: AppColors.slate, bg: const Color(0xFFEEF0F2));
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = _colors;
    return Transform.rotate(
      angle: -0.02,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
        decoration: BoxDecoration(
          color: c.bg,
          borderRadius: BorderRadius.circular(4),
          border: Border.all(color: c.fg, width: 1.3),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(width: 4, height: 4, decoration: BoxDecoration(color: c.fg, shape: BoxShape.circle)),
            const SizedBox(width: 5),
            Text(
              label.toUpperCase(),
              style: AppTheme.mono(size: 10.5, weight: FontWeight.w600, color: c.fg).copyWith(letterSpacing: 0.4),
            ),
          ],
        ),
      ),
    );
  }
}
