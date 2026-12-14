<?php

namespace App\Http;

use function App\Support\curl_setopt;

function imported($ch): void
{
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
}
