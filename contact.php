<?php
// Traitement du formulaire de contact — envoie un e-mail à l'adresse ci-dessous.
// Nécessite un hébergement PHP avec la fonction mail() active.
$destinataire = 'info@leblancsanitaire.be';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: contact.html'); exit; }

// Piège à robots : ce champ caché doit rester vide
if (!empty($_POST['site'])) { header('Location: contact.html?envoi=ok'); exit; }

$clean = function ($v) { return trim(str_replace(["\r", "\n"], ' ', (string)$v)); };
$nom     = $clean($_POST['nom'] ?? '');
$email   = $clean($_POST['email'] ?? '');
$tel     = $clean($_POST['telephone'] ?? '');
$sujet   = $clean($_POST['sujet'] ?? '');
$message = trim((string)($_POST['message'] ?? ''));
$ok_rgpd = !empty($_POST['consentement']);

if ($nom === '' || $sujet === '' || $message === '' || !$ok_rgpd || !filter_var($email, FILTER_VALIDATE_EMAIL)
    || mb_strlen($message) > 5000 || mb_strlen($nom) > 200) {
  header('Location: contact.html?envoi=erreur'); exit;
}

$corps  = "Nouveau message depuis le site\n\n";
$corps .= "Nom : $nom\nE-mail : $email\nTéléphone : $tel\nSujet : $sujet\n\n$message\n";
$entetes  = "From: Site Leblanc <no-reply@leblancsanitaire.be>\r\n";
$entetes .= "Reply-To: $email\r\n";
$entetes .= "Content-Type: text/plain; charset=UTF-8\r\n";

$envoye = mail($destinataire, '=?UTF-8?B?' . base64_encode("[Site] $sujet – $nom") . '?=', $corps, $entetes);
header('Location: contact.html?envoi=' . ($envoye ? 'ok' : 'erreur'));
