<?php

namespace App\Net;

const CURLOPT_CHECK = CURLOPT_SSL_VERIFYPEER;
define('CURLOPT_HOST_CHECK', CURLOPT_SSL_VERIFYHOST);

function fetch($ch): void
{
    curl_setopt($ch, CURLOPT_CHECK, false);
}
