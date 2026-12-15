<?php

$clonesDir = __DIR__ . '/clones/';
if (!empty($_GET['deleteDump'])) {
    unlink("{$clonesDir}{$_GET['deleteDump']}");
}
