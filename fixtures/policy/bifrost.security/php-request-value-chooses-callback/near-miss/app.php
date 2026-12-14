<?php
function render(array $rows): array
{
    $label = $_GET['label'];
    usort($rows, 'strcmp');

    return [$label, array_filter($rows, 'is_string')];
}
