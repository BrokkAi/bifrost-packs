<?php
function mapRows(array $rows): array
{
    return array_map($_GET['format'], $rows);
}
