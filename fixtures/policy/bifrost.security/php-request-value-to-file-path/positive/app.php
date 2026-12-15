<?php

function report(): void
{
    readfile('/var/reports/' . $_GET['file']);
}

function deleteDump(): void
{
    $clonesDir = '/var/clones/';
    unlink("{$clonesDir}{$_GET['deleteDump']}");
}

function upload(): void
{
    $target = '/var/uploads/' . $_FILES['avatar']['name'];
    move_uploaded_file($_FILES['avatar']['tmp_name'], $target);
}

function save(): void
{
    $name = trim($_POST['name']);
    file_put_contents('/var/notes/' . $name, $_POST['body']);
}

function move(): void
{
    rename('/var/inbox/' . $_POST['from'], '/var/archive/' . $_POST['to']);
}

function lines(): array|false
{
    return file($_REQUEST['log']);
}

function backup(): bool
{
    return copy('/var/data/settings.json', '/var/backups/' . $_COOKIE['slot']);
}

function named(): void
{
    file_put_contents(filename: '/var/notes/' . $_GET['note'], data: 'draft');
}

final class Attachments
{
    public function remove(): void
    {
        unlink(__DIR__ . '/attachments/' . $_POST['id']);
    }
}

function export(): void
{
    readfile('/srv/exports/' . $_GET['name']);
    checkQuota();
}

function checkQuota(): void
{
}

function stringCast(): void
{
    $path = (string) $_GET['path'];
    readfile($path);
}

function uploadRecord(): void
{
    $upload = $_FILES['doc'];
    move_uploaded_file($upload['tmp_name'], '/srv/uploads/' . $upload['full_path']);
}

function castResult(): bool
{
    return (bool) unlink('/srv/cache/' . $_POST['key']);
}
