import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../core/theme.dart';
import '../../models/models.dart';
import '../../widgets/state_widgets.dart';

class SaisieNoteScreen extends StatefulWidget {
  const SaisieNoteScreen({super.key});

  @override
  State<SaisieNoteScreen> createState() => _SaisieNoteScreenState();
}

class _SaisieNoteScreenState extends State<SaisieNoteScreen> {
  final _formKey = GlobalKey<FormState>();
  final _valeurCtrl = TextEditingController();
  final _commentaireCtrl = TextEditingController();

  bool _loadingRefs = true;
  bool _saving = false;
  String? _error;
  String? _success;

  List<Eleve> _eleves = [];
  List<Map<String, dynamic>> _matieres = [];
  List<Map<String, dynamic>> _periodes = [];

  int? _eleveId;
  int? _matiereId;
  int? _periodeId;
  String _typeEval = 'devoir surveillé';
  DateTime _dateEval = DateTime.now();

  @override
  void initState() {
    super.initState();
    _loadRefs();
  }

  @override
  void dispose() {
    _valeurCtrl.dispose();
    _commentaireCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadRefs() async {
    setState(() => _loadingRefs = true);
    try {
      final elevesRes = await ApiClient.instance.list('/api/eleves/eleves/', params: {'page_size': 300});
      final matieresRes = await ApiClient.instance.list('/api/pedagogie/matieres/', params: {'page_size': 200});
      final periodesRes = await ApiClient.instance.list('/api/pedagogie/periodes-eval/', params: {'page_size': 50});

      setState(() {
        _eleves = ((elevesRes['results'] as List?) ?? []).map((e) => Eleve.fromJson(e)).toList();
        _matieres = ((matieresRes['results'] as List?) ?? []).cast<Map<String, dynamic>>();
        _periodes = ((periodesRes['results'] as List?) ?? []).cast<Map<String, dynamic>>();
      });
    } catch (_) {
      setState(() => _error = 'Impossible de charger les données de référence.');
    } finally {
      setState(() => _loadingRefs = false);
    }
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _saving = true;
      _error = null;
      _success = null;
    });

    try {
      await ApiClient.instance.create('/api/pedagogie/notes/', {
        'eleve': _eleveId,
        'matiere': _matiereId,
        'periode': _periodeId,
        'valeur': _valeurCtrl.text.replaceAll(',', '.'),
        'type_eval': _typeEval,
        'date_eval': _dateEval.toIso8601String().split('T').first,
        'commentaire': _commentaireCtrl.text,
      });
      setState(() {
        _success = 'Note enregistrée avec succès.';
        _valeurCtrl.clear();
        _commentaireCtrl.clear();
      });
    } catch (e) {
      setState(() => _error = "Impossible d'enregistrer la note. Vérifiez les champs et vos droits.");
    } finally {
      setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Saisir une note')),
      body: _loadingRefs
          ? const LoadingState()
          : SingleChildScrollView(
              padding: const EdgeInsets.all(18),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (_error != null) _Banner(text: _error!, color: AppColors.clay, bg: AppColors.claySoft),
                    if (_success != null) _Banner(text: _success!, color: AppColors.sage, bg: AppColors.sageSoft),
                    if (_error != null || _success != null) const SizedBox(height: 14),

                    DropdownButtonFormField<int>(
                      value: _eleveId,
                      decoration: const InputDecoration(labelText: 'Élève'),
                      isExpanded: true,
                      items: _eleves
                          .map((e) => DropdownMenuItem(value: e.id, child: Text('${e.displayName} — ${e.matricule}')))
                          .toList(),
                      onChanged: (v) => setState(() => _eleveId = v),
                      validator: (v) => v == null ? 'Champ requis' : null,
                    ),
                    const SizedBox(height: 14),

                    DropdownButtonFormField<int>(
                      value: _matiereId,
                      decoration: const InputDecoration(labelText: 'Matière'),
                      isExpanded: true,
                      items: _matieres
                          .map((m) => DropdownMenuItem(value: m['id_matiere'] as int, child: Text(m['libelle'])))
                          .toList(),
                      onChanged: (v) => setState(() => _matiereId = v),
                      validator: (v) => v == null ? 'Champ requis' : null,
                    ),
                    const SizedBox(height: 14),

                    DropdownButtonFormField<int>(
                      value: _periodeId,
                      decoration: const InputDecoration(labelText: 'Période'),
                      isExpanded: true,
                      items: _periodes
                          .map((p) => DropdownMenuItem(value: p['id_periode'] as int, child: Text(p['libelle'])))
                          .toList(),
                      onChanged: (v) => setState(() => _periodeId = v),
                      validator: (v) => v == null ? 'Champ requis' : null,
                    ),
                    const SizedBox(height: 14),

                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _valeurCtrl,
                            decoration: const InputDecoration(labelText: 'Note (/20)'),
                            keyboardType: const TextInputType.numberWithOptions(decimal: true),
                            validator: (v) {
                              if (v == null || v.isEmpty) return 'Champ requis';
                              final n = double.tryParse(v.replaceAll(',', '.'));
                              if (n == null || n < 0 || n > 20) return 'Entre 0 et 20';
                              return null;
                            },
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: DropdownButtonFormField<String>(
                            value: _typeEval,
                            decoration: const InputDecoration(labelText: "Type d'éval."),
                            items: const [
                              DropdownMenuItem(value: 'devoir surveillé', child: Text('Devoir surveillé')),
                              DropdownMenuItem(value: 'examen', child: Text('Examen')),
                              DropdownMenuItem(value: 'oral', child: Text('Oral')),
                              DropdownMenuItem(value: 'travaux pratiques', child: Text('TP')),
                              DropdownMenuItem(value: 'contrôle continu', child: Text('Contrôle continu')),
                              DropdownMenuItem(value: 'projet', child: Text('Projet')),
                            ],
                            onChanged: (v) => setState(() => _typeEval = v!),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 14),

                    InkWell(
                      onTap: () async {
                        final picked = await showDatePicker(
                          context: context,
                          initialDate: _dateEval,
                          firstDate: DateTime(2020),
                          lastDate: DateTime(2035),
                        );
                        if (picked != null) setState(() => _dateEval = picked);
                      },
                      child: InputDecorator(
                        decoration: const InputDecoration(labelText: "Date de l'évaluation"),
                        child: Text('${_dateEval.day}/${_dateEval.month}/${_dateEval.year}'),
                      ),
                    ),
                    const SizedBox(height: 14),

                    TextFormField(
                      controller: _commentaireCtrl,
                      decoration: const InputDecoration(labelText: 'Commentaire (optionnel)'),
                      maxLines: 2,
                    ),
                    const SizedBox(height: 22),

                    ElevatedButton(
                      onPressed: _saving ? null : _submit,
                      child: _saving
                          ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                          : const Text('Enregistrer la note'),
                    ),
                  ],
                ),
              ),
            ),
    );
  }
}

class _Banner extends StatelessWidget {
  final String text;
  final Color color;
  final Color bg;
  const _Banner({required this.text, required this.color, required this.bg});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(8)),
      child: Text(text, style: TextStyle(color: color, fontSize: 12.5)),
    );
  }
}
