<?php

function nameOnly(): void
{
    readfile(basename($_GET['file']));
}

function numericId(): void
{
    readfile('/var/invoices/' . (int) $_GET['id'] . '.pdf');
}

function bodyOnly(): void
{
    file_put_contents('/var/log/feedback.txt', $_POST['message'] . "\n", FILE_APPEND);
}

function temporaryUpload(): void
{
    move_uploaded_file($_FILES['avatar']['tmp_name'], '/var/uploads/avatar.png');
}

function fixedFile(): void
{
    $format = $_GET['format'] ?? 'pdf';
    readfile('/var/reports/latest.pdf');
    echo $format;
}

final class Storage
{
    public function readfile(string $name): void
    {
    }

    public function serve(): void
    {
        $this->readfile($_GET['file']);
    }
}

function uploadName(): void
{
    move_uploaded_file($_FILES['doc']['tmp_name'], '/srv/uploads/' . $_FILES['doc']['name']);
}

function uploadRecordName(): void
{
    $upload = $_FILES['doc'];
    move_uploaded_file($upload['tmp_name'], '/srv/uploads/' . $upload['name']);
}
