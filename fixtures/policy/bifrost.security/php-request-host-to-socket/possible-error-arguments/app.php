<?php

function ping(): mixed
{
    return fsockopen($_GET['host'], 80, $errno, $errstr, 5.0);
}

function client(): mixed
{
    return stream_socket_client('tcp://' . $_POST['host'] . ':80', $errno, $errstr, 5.0);
}
