<?php

namespace Lib;

function readfile(string $name): void
{
}

function shadowed(): void
{
    readfile($_GET['file']);
}
