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
