<?php

$cart = unserialize($_COOKIE['cart']);

if (isset($_POST['filter'])) {
    $filter = unserialize(base64_decode($_POST['filter']));
}

function load_options(string $file)
{
    return unserialize(file_get_contents($file));
}
?>
<p><?= unserialize($row['title']) ?></p>
