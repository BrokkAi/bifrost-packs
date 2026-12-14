<?php
// The exchange rate comes from a URL that file_get_contents opens. The summary
// that bifrost.php-xml-summaries gives this builtin declares a possible network
// effect, so a complete run must report the boundary and never call it clean.
namespace App;

function total(array $order): int
{
    $rate = \file_get_contents('https://rates.example.com/eur');
    return (int) $rate * $order['amount'];
}
