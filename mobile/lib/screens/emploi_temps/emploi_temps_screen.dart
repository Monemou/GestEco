import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../core/theme.dart';
import '../../models/models.dart';
import '../../widgets/state_widgets.dart';

const _joursOrdre = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'];

class EmploiTempsScreen extends StatefulWidget {
  const EmploiTempsScreen({super.key});

  @override
  State<EmploiTempsScreen> createState() => _EmploiTempsScreenState();
}

class _EmploiTempsScreenState extends State<EmploiTempsScreen> {
  late Future<Map<String, List<Creneau>>> _future;

  @override
  void initState() {
    super.initState();
    _future = _load();
  }

  Future<Map<String, List<Creneau>>> _load() async {
    final res = await ApiClient.instance.list('/api/emploi-temps/creneaux/', params: {'page_size': 200});
    final results = (res['results'] as List?) ?? [];
    final creneaux = results.map((e) => Creneau.fromJson(e as Map<String, dynamic>)).toList();

    final grouped = <String, List<Creneau>>{for (final j in _joursOrdre) j: []};
    for (final c in creneaux) {
      grouped.putIfAbsent(c.jour, () => []).add(c);
    }
    for (final list in grouped.values) {
      list.sort((a, b) => a.heureDebut.compareTo(b.heureDebut));
    }
    return grouped;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Emploi du temps')),
      body: FutureBuilder<Map<String, List<Creneau>>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) return const LoadingState();
          if (snapshot.hasError) {
            return ErrorState(message: "Impossible de charger l'emploi du temps.", onRetry: () => setState(() => _future = _load()));
          }
          final grouped = snapshot.data ?? {};
          final hasAny = grouped.values.any((l) => l.isNotEmpty);
          if (!hasAny) return const EmptyState(message: 'Aucun créneau disponible pour le moment.');

          return RefreshIndicator(
            onRefresh: () async => setState(() => _future = _load()),
            child: ListView(
              padding: const EdgeInsets.all(16),
              children: _joursOrdre.where((j) => (grouped[j] ?? []).isNotEmpty).map((jour) {
                final creneauxJour = grouped[jour]!;
                return Padding(
                  padding: const EdgeInsets.only(bottom: 18),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(jour, style: Theme.of(context).textTheme.titleLarge),
                      const SizedBox(height: 8),
                      ...creneauxJour.map((c) => RegistryCard(
                            child: Row(
                              children: [
                                SizedBox(
                                  width: 74,
                                  child: Text(
                                    '${c.heureDebut}\n${c.heureFin}',
                                    style: AppTheme.mono(size: 11.5, color: AppColors.slate),
                                  ),
                                ),
                                Container(width: 1, height: 30, color: AppColors.border),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text(c.matiereLibelle, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5)),
                                      const SizedBox(height: 2),
                                      Text('${c.enseignantNom} · Salle ${c.salleNom}',
                                          style: const TextStyle(fontSize: 12, color: AppColors.slate)),
                                    ],
                                  ),
                                ),
                              ],
                            ),
                          )),
                    ],
                  ),
                );
              }).toList(),
            ),
          );
        },
      ),
    );
  }
}
