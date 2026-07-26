import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Palette et typographie — cohérentes avec le frontend Vue.js
/// (voir frontend/src/assets/design-tokens.css pour la référence).
class AppColors {
  static const ink = Color(0xFF14213D);
  static const paper = Color(0xFFF6F3ED);
  static const surface = Color(0xFFFFFFFF);
  static const indigo = Color(0xFF1D3461);
  static const indigoLight = Color(0xFF2E4C82);
  static const amber = Color(0xFFE3A008);
  static const amberSoft = Color(0xFFFBEECB);
  static const sage = Color(0xFF4C7A5D);
  static const sageSoft = Color(0xFFE3EDE6);
  static const clay = Color(0xFFB23A48);
  static const claySoft = Color(0xFFF5E2E2);
  static const slate = Color(0xFF64707F);
  static const border = Color(0xFFE4DDCD);
}

class AppTheme {
  static ThemeData light() {
    final base = ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(seedColor: AppColors.indigo).copyWith(
        primary: AppColors.indigo,
        secondary: AppColors.amber,
        error: AppColors.clay,
        surface: AppColors.surface,
      ),
      scaffoldBackgroundColor: AppColors.paper,
    );

    final bodyFont = GoogleFonts.ibmPlexSansTextTheme(base.textTheme);
    final displayFont = GoogleFonts.frauncesTextTheme(base.textTheme);

    return base.copyWith(
      textTheme: bodyFont.copyWith(
        headlineLarge: displayFont.headlineLarge?.copyWith(
          fontWeight: FontWeight.w600,
          color: AppColors.ink,
        ),
        headlineMedium: displayFont.headlineMedium?.copyWith(
          fontWeight: FontWeight.w600,
          color: AppColors.ink,
        ),
        titleLarge: displayFont.titleLarge?.copyWith(
          fontWeight: FontWeight.w600,
          color: AppColors.ink,
        ),
        bodyLarge: bodyFont.bodyLarge?.copyWith(color: AppColors.ink),
        bodyMedium: bodyFont.bodyMedium?.copyWith(color: AppColors.ink),
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: AppColors.indigo,
        foregroundColor: Colors.white,
        elevation: 0,
        titleTextStyle: GoogleFonts.fraunces(
          fontSize: 19,
          fontWeight: FontWeight.w600,
          color: Colors.white,
        ),
      ),
      cardTheme: CardThemeData(
        color: AppColors.surface,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: const BorderSide(color: AppColors.border),
        ),
        margin: EdgeInsets.zero,
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: AppColors.indigo,
          foregroundColor: Colors.white,
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 20),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
          textStyle: GoogleFonts.ibmPlexSans(fontWeight: FontWeight.w600, fontSize: 14.5),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: AppColors.surface,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(8),
          borderSide: const BorderSide(color: AppColors.border),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(8),
          borderSide: const BorderSide(color: AppColors.border),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(8),
          borderSide: const BorderSide(color: AppColors.indigo, width: 1.5),
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
      ),
      bottomNavigationBarTheme: const BottomNavigationBarThemeData(
        backgroundColor: AppColors.surface,
        selectedItemColor: AppColors.indigo,
        unselectedItemColor: AppColors.slate,
        type: BottomNavigationBarType.fixed,
      ),
    );
  }

  /// Police à chasse fixe pour matricules, montants, dates — cohérence "registre"
  /// avec le frontend (IBM Plex Mono).
  static TextStyle mono({double size = 13, FontWeight weight = FontWeight.w500, Color? color}) {
    return GoogleFonts.ibmPlexMono(fontSize: size, fontWeight: weight, color: color ?? AppColors.ink);
  }
}
