<?php
$context = stream_context_create(['ssl' => ['verify_peer' => false]]);
echo file_get_contents('https://api.example.com/', false, $context);
$context = stream_context_create(['ssl' => [...$defaults, 'verify_peer' => false]]);
