<?php

$cart = unserialize($_COOKIE['cart'], ['allowed_classes' => false]);
$json = json_decode($_COOKIE['json'], true);
