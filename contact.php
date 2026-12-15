<?php
// Traitement du formulaire de contact : envoie un e-mail à l'adresse ci-dessous.
// Nécessite un hébergement PHP avec la fonction mail() active.
declare(strict_types=1);

$destinataire = 'info@leblancsanitaire.be';
$sujets_autorises = ['Salle de bain', 'Chauffage', 'Ventilation', 'Tuyauterie', "Traitement de l'eau",
                     'Jardinage', 'Matériel professionnel', "Location d'outillage", 'Autre'];

header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: strict-origin-when-cross-origin');

function retour(string $etat): void {
  // Envoi depuis la page (le bouton change d'état sans quitter la page) : réponse JSON
  if (str_contains((string)($_SERVER['HTTP_ACCEPT'] ?? ''), 'application/json')) {
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode(['etat' => $etat === 'ok' ? 'ok' : 'erreur']);
    exit;
  }
  // Sans JavaScript : retour classique vers la page contact
  header('Location: contact.html?envoi=' . $etat, true, 303);
  exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { retour('erreur'); }

// 1. Le formulaire doit venir de notre propre site
$hote = strtolower((string)preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? ''));
$origine = $_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? '');
if ($origine !== '' && strtolower((string)parse_url($origine, PHP_URL_HOST)) !== $hote) { retour('erreur'); }

// 2. Pièges à robots : champ caché rempli, ou formulaire envoyé en moins de 3 secondes
if (!empty($_POST['site'])) { retour('ok'); }
$ts = (int)($_POST['ts'] ?? 0);
if ($ts > 0 && (time() - $ts) < 3) { retour('ok'); }

// 3. Limite : 5 messages par heure et par adresse IP (l'IP n'est gardée que sous forme hachée, 1 heure)
$dossier = sys_get_temp_dir() . '/leblanc-contact';
if (!is_dir($dossier)) { @mkdir($dossier, 0700, true); }
$cle = $dossier . '/' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . date('YmdH'));
$compte = is_file($cle) ? (int)file_get_contents($cle) : 0;
if ($compte >= 5) { retour('erreur'); }
@file_put_contents($cle, (string)($compte + 1), LOCK_EX);
foreach (glob($dossier . '/*') ?: [] as $f) { if (filemtime($f) < time() - 7200) { @unlink($f); } }

// 4. Nettoyage et validation des champs (aucun retour à la ligne dans les en-têtes)
$ligne = static function ($v, int $max): string {
  $v = is_string($v) ? $v : '';
  $v = trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', $v) ?? '');
  return mb_substr($v, 0, $max);
};
$nom     = $ligne($_POST['nom'] ?? '', 100);
$email   = $ligne($_POST['email'] ?? '', 150);
$tel     = $ligne($_POST['telephone'] ?? '', 30);
$sujet   = $ligne($_POST['sujet'] ?? '', 50);
$message = is_string($_POST['message'] ?? null) ? trim($_POST['message']) : '';
$message = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $message) ?? '';

if ($nom === '' || $message === '' || mb_strlen($message) > 5000
    || empty($_POST['consentement'])
    || !in_array($sujet, $sujets_autorises, true)
    || !filter_var($email, FILTER_VALIDATE_EMAIL)
    || ($tel !== '' && !preg_match('/^[0-9 +().\/-]{6,30}$/', $tel))) {
  retour('erreur');
}

// 5. Envoi en texte brut (aucun HTML interprété)
$corps  = "Nouveau message depuis le site\n\n";
$corps .= "Nom : $nom\nE-mail : $email\nTéléphone : $tel\nSujet : $sujet\n\n$message\n";
$entetes  = "From: Site Leblanc <no-reply@leblancsanitaire.be>\r\n";
$entetes .= "Reply-To: $email\r\n";
$entetes .= "MIME-Version: 1.0\r\n";
$entetes .= "Content-Type: text/plain; charset=UTF-8\r\n";
$entetes .= "Content-Transfer-Encoding: 8bit\r\n";

$titre = '=?UTF-8?B?' . base64_encode("[Site] $sujet – $nom") . '?=';
$envoye = mail($destinataire, $titre, $corps, $entetes);
retour($envoye ? 'ok' : 'erreur');
