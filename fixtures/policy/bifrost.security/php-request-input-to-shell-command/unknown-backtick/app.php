<?php
function ping(): ?string
{
    $host = $_GET['host'];

    return `ping -c 1 $host`;
}
