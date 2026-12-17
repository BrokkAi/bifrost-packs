<?php

$url = $_GET['url'];
if (filter_var($url, FILTER_VALIDATE_URL) === false) {
    exit('Invalid URL');
}
echo file_get_contents($url);
