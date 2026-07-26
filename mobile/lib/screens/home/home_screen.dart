import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../core/theme.dart';
import '../../services/auth_provider.dart';
import '../auth/login_screen.dart';
import '../notes/notes_screen.dart';
import '../notes/saisie_note_screen.dart';
import '../absences/absences_screen.dart';
import '../absences/signaler_absence_screen.dart';
import '../bulletins/bulletins_screen.dart';
import '../paiements/paiements_screen.dart';
import '../emploi_temps/emploi_temps_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  Future<void> _confirmLogout(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Déconnexion'),
        content: const Text('Voulez-vous vraiment vous déconnecter ?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Annuler')),
          TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Déconnexion')),
        ],
      ),
    );
    if (confirmed == true && context.mounted) {
      await context.read<AuthProvider>().logout();
      if (context.mounted) {
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (_) => const LoginScreen()),
          (route) => false,
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();

    return Scaffold(
      appBar: AppBar(
        title: const Text('École Privée'),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            tooltip: 'Déconnexion',
            onPressed: () => _confirmLogout(context),
          ),
        ],
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(18),
          children: [
            _GreetingCard(auth: auth),
            const SizedBox(height: 20),

            if (auth.role == AppRole.famille && auth.elevesLies.length > 1) ...[
              _ChildSelector(auth: auth),
              const SizedBox(height: 20),
            ],

            if (auth.role == AppRole.staff) ..._staffModules(context),
            if (auth.role == AppRole.famille) ..._familleModules(context, auth),
            if (auth.role == AppRole.inconnu) const _NoProfileNotice(),
          ],
        ),
      ),
    );
  }

  List<Widget> _staffModules(BuildContext context) {
    return [
      Text('Modules', style: Theme.of(context).textTheme.titleLarge),
      const SizedBox(height: 12),
      _ModuleGrid(items: [
        _ModuleItem(
          icon: Icons.edit_note,
          label: 'Saisir une note',
          color: AppColors.indigo,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const SaisieNoteScreen())),
        ),
        _ModuleItem(
          icon: Icons.event_busy,
          label: 'Signaler une absence',
          color: AppColors.clay,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const SignalerAbsenceScreen())),
        ),
        _ModuleItem(
          icon: Icons.schedule,
          label: 'Emploi du temps',
          color: AppColors.sage,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const EmploiTempsScreen())),
        ),
      ]),
    ];
  }

  List<Widget> _familleModules(BuildContext context, AuthProvider auth) {
    final eleveId = auth.selectedEleveId;
    return [
      Text('Modules', style: Theme.of(context).textTheme.titleLarge),
      const SizedBox(height: 12),
      _ModuleGrid(items: [
        _ModuleItem(
          icon: Icons.grade_outlined,
          label: 'Notes',
          color: AppColors.indigo,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => NotesScreen(eleveId: eleveId))),
        ),
        _ModuleItem(
          icon: Icons.description_outlined,
          label: 'Bulletins',
          color: AppColors.sage,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => BulletinsScreen(eleveId: eleveId))),
        ),
        _ModuleItem(
          icon: Icons.event_busy_outlined,
          label: 'Absences',
          color: AppColors.clay,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => AbsencesScreen(eleveId: eleveId))),
        ),
        _ModuleItem(
          icon: Icons.payments_outlined,
          label: 'Paiements',
          color: AppColors.amber,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => PaiementsScreen(eleveId: eleveId))),
        ),
        _ModuleItem(
          icon: Icons.schedule_outlined,
          label: 'Emploi du temps',
          color: AppColors.indigoLight,
          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const EmploiTempsScreen())),
        ),
      ]),
    ];
  }
}

class _GreetingCard extends StatelessWidget {
  final AuthProvider auth;
  const _GreetingCard({required this.auth});

  @override
  Widget build(BuildContext context) {
    final roleLabel = switch (auth.role) {
      AppRole.staff => auth.personnel?.posteIntitule ?? 'Personnel',
      AppRole.famille => auth.elevesLies.length > 1 ? 'Compte famille' : 'Élève',
      AppRole.inconnu => 'Compte',
    };

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: AppColors.indigo,
        borderRadius: BorderRadius.circular(14),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(roleLabel.toUpperCase(), style: AppTheme.mono(size: 10.5, weight: FontWeight.w700, color: AppColors.amber)),
          const SizedBox(height: 6),
          Text(
            auth.displayName,
            style: Theme.of(context).textTheme.headlineMedium?.copyWith(color: Colors.white),
          ),
        ],
      ),
    );
  }
}

class _ChildSelector extends StatelessWidget {
  final AuthProvider auth;
  const _ChildSelector({required this.auth});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.border),
      ),
      child: DropdownButtonHideUnderline(
        child: DropdownButton<int>(
          isExpanded: true,
          value: auth.selectedEleveId,
          icon: const Icon(Icons.expand_more),
          items: auth.elevesLies
              .map((e) => DropdownMenuItem(value: e.id, child: Text('${e.displayName} — ${e.niveauLibelle ?? ""}')))
              .toList(),
          onChanged: (id) {
            if (id != null) auth.selectEleve(id);
          },
        ),
      ),
    );
  }
}

class _ModuleItem {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback onTap;
  _ModuleItem({required this.icon, required this.label, required this.color, required this.onTap});
}

class _ModuleGrid extends StatelessWidget {
  final List<_ModuleItem> items;
  const _ModuleGrid({required this.items});

  @override
  Widget build(BuildContext context) {
    return GridView.count(
      crossAxisCount: 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      mainAxisSpacing: 12,
      crossAxisSpacing: 12,
      childAspectRatio: 1.3,
      children: items.map((item) {
        return Material(
          color: AppColors.surface,
          borderRadius: BorderRadius.circular(12),
          child: InkWell(
            borderRadius: BorderRadius.circular(12),
            onTap: item.onTap,
            child: Container(
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: AppColors.border),
              ),
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Icon(item.icon, color: item.color, size: 26),
                  Text(item.label, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5)),
                ],
              ),
            ),
          ),
        );
      }).toList(),
    );
  }
}

class _NoProfileNotice extends StatelessWidget {
  const _NoProfileNotice();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(color: AppColors.claySoft, borderRadius: BorderRadius.circular(10)),
      child: const Text(
        "Aucun profil (personnel, élève ou parent) n'est associé à ce compte. "
        "Contactez l'administration de l'établissement.",
        style: TextStyle(color: AppColors.clay),
      ),
    );
  }
}
