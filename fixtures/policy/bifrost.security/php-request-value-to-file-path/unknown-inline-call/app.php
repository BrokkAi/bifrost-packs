<?php

function nameOnly(): void
{
    readfile('/var/reports/' . basename($_GET['file']));
}

function trimmed(): void
{
    readfile('/var/reports/' . trim($_GET['file']));
}

function localName(): void
{
    $name = basename($_GET['file']);
    readfile('/var/reports/' . $name);
}

function recordBaseName(): void
{
    $upload = $_FILES['doc'];
    move_uploaded_file($upload['tmp_name'], '/srv/uploads/' . basename($upload['name']));
}

function baseNameDirectory(): void
{
    $dir = basename($_GET['dir']);
    readfile('/srv/uploads/' . $dir . '/secret.txt');
}
