<?php
// 4N Telecom website — sends contact / demo / quote requests to the company inbox.
// Every request is also appended to a CSV outside the web root (../4n-website-requests.csv) so nothing is lost.
date_default_timezone_set('Asia/Riyadh');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

$TO = 'info@4ntelecom.com';
$FROM = 'no-reply@4ntelecom.com';

function out($ok, $code = 200, $msg = '') { http_response_code($code); echo json_encode(['ok' => $ok, 'error' => $msg]); exit; }
function field($k, $max = 2000) {
  $v = isset($_POST[$k]) ? (is_array($_POST[$k]) ? implode(', ', $_POST[$k]) : $_POST[$k]) : '';
  $v = trim(str_replace(["\r\n", "\r"], "\n", (string)$v));
  return mb_substr($v, 0, $max, 'UTF-8');
}
function oneLine($s) { return trim(preg_replace('/[\r\n\t]+/', ' ', $s)); }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(false, 405, 'POST only');

// honeypot: people never see this field, bots fill it
if (field('website') !== '') out(true);

// simple rate limit: 6 requests per IP per 10 minutes
$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
$rlFile = sys_get_temp_dir() . '/4n_rl_' . md5($ip);
$now = time();
$hits = array_filter(@json_decode(@file_get_contents($rlFile), true) ?: [], function ($t) use ($now) { return $t > $now - 600; });
if (count($hits) >= 6) out(false, 429, 'Too many requests');
$hits[] = $now; @file_put_contents($rlFile, json_encode(array_values($hits)));

$kind = field('request_type', 20);
$titles = ['contact' => ['Contact request', 'طلب تواصل'], 'demo' => ['Demo request', 'طلب عرض توضيحي'], 'quote' => ['Quote request', 'طلب عرض سعر']];
if (!isset($titles[$kind])) out(false, 422, 'Unknown request type');

$name = oneLine(field('name', 120));
$email = oneLine(field('email', 160));
if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) out(false, 422, 'Name and a valid e-mail are required');

$labels = [
  'name' => 'Name / الاسم', 'company' => 'Company / الشركة', 'email' => 'E-mail / البريد', 'phone' => 'Phone / الهاتف',
  'service' => 'Solution / الحل', 'services' => 'Services / الخدمات', 'date' => 'Preferred date / الموعد',
  'sites' => 'Sites / المواقع', 'timeline' => 'Timeline / موعد التنفيذ', 'message' => 'Message / الرسالة',
];
$lines = []; $row = [date('Y-m-d H:i:s'), $kind];
foreach ($labels as $k => $label) {
  $v = field($k);
  $row[] = $v;
  if ($v !== '') $lines[] = $label . ': ' . ($k === 'message' ? "\n" . $v : oneLine($v));
}
$row[] = $ip;

$body = $titles[$kind][0] . ' — ' . $titles[$kind][1] . "\n" . str_repeat('-', 40) . "\n" . implode("\n", $lines)
  . "\n" . str_repeat('-', 40) . "\nSent from the website 4ntelecom.com — " . date('Y-m-d H:i') . "\nReply to this e-mail to answer the customer directly.\n";

$subject = '=?UTF-8?B?' . base64_encode('4N Website — ' . $titles[$kind][0] . ' — ' . $name) . '?=';
$fromName = '=?UTF-8?B?' . base64_encode('4N Telecom Website') . '?=';
$headers = "From: $fromName <$FROM>\r\nReply-To: " . oneLine($email) . "\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\nX-Mailer: 4N-Website";

// keep a copy first, so a mail problem never loses a request
$csv = dirname(__DIR__) . '/4n-website-requests.csv';
if ($fh = @fopen($csv, 'a')) { if (filesize($csv) === 0) fputcsv($fh, ['time', 'type', 'name', 'company', 'email', 'phone', 'service', 'services', 'date', 'sites', 'timeline', 'message', 'ip']); fputcsv($fh, $row); fclose($fh); }

$sent = @mail($TO, $subject, $body, $headers, '-f' . $FROM);
if (!$sent) out(false, 500, 'Mail could not be sent');
out(true);
