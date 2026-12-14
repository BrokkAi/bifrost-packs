<?php

const HOSTS = ['status.example', 'test.status.example'];
const HOST = 'status.example';
const TRUNK = 'trunk.status.example';

function hostInList(): mixed
{
    $host = $_GET['host'];
    if (!in_array($host, HOSTS, true)) {
        return null;
    }
    return fsockopen($host, 80);
}

function checkedInPlace(): mixed
{
    if (in_array($_GET['host'], HOSTS, true)) {
        return fsockopen($_GET['host'], 80);
    }
    return null;
}

function hostCompared(): mixed
{
    $host = $_GET['host'];
    if ($host !== 'status.example') {
        return null;
    }
    return stream_socket_client("tcp://$host:80");
}

function lowered(): mixed
{
    $host = $_POST['host'];
    if (strtolower($host) !== 'status.example') {
        return null;
    }
    return fsockopen($host, 80);
}

function mapKey(): mixed
{
    $ports = ['status.example' => 80];
    $host = $_GET['host'];
    if (!isset($ports[$host])) {
        return null;
    }
    return fsockopen($host, 80);
}

function parenthesized(): mixed
{
    if (($_GET['host'] ?? '') === 'status.example') {
        return fsockopen($_GET['host'], 443);
    }
    return null;
}

function shortConstant(): mixed
{
    if ($_GET['host'] === HOST) {
        return fsockopen($_GET['host'], 443);
    }
    return null;
}

function qualifiedConstant(): mixed
{
    if (\TRUNK !== $_GET['host']) {
        return null;
    }
    return fsockopen($_GET['host'], 443);
}

function matched(): mixed
{
    return match ($_GET['host']) {
        'status.example' => fsockopen($_GET['host'], 80),
        default => null,
    };
}

function ownCheck(): mixed
{
    $host = $_GET['host'];
    if (!is_allowed_host($host)) {
        return null;
    }
    return fsockopen($host, 80);
}

function is_allowed_host(string $host): bool
{
    return in_array($host, HOSTS, true);
}
