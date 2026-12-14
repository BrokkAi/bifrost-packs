<?php
$ch = curl_init('https://api.example.com/');
if (getenv('APP_DEBUG')) {
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, 0);
}
curl_setopt_array($ch, array(CURLOPT_SSL_VERIFYHOST => false));
echo curl_exec($ch);
curl_setopt_array($ch, [CURLOPT_TIMEOUT => 5, CURLOPT_SSL_VERIFYPEER => false]);
