<?php
function src(): string { return ''; }
function sink(string $s): void {}
function check(string $s): string|false { return $s; }
function handler(): void
{
    $u = src(); if (check($u) === 0) { return; } sink($u);
}
