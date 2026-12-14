<?php

const OPTIONS = ['allowed_classes' => false];

function variable(string $raw, array $options): mixed
{
    return unserialize($raw, $options);
}

function constant_options(string $raw): mixed
{
    return unserialize($raw, OPTIONS);
}

function variable_classes(string $raw, $classes): mixed
{
    return unserialize($raw, ['allowed_classes' => $classes]);
}

function merged(string $raw, array $extra): mixed
{
    return unserialize($raw, ['allowed_classes' => false, ...$extra]);
}

function misspelled_key(string $raw): mixed
{
    return unserialize($raw, ['allowed_class' => false]);
}

function commented(string $raw): mixed
{
    return unserialize($raw, ['allowed_classes' => /* no objects */ false]);
}

function unpacked(array $arguments): mixed
{
    return unserialize(...$arguments);
}

function other_case(string $raw): mixed
{
    return UnSerialize($raw);
}

function callable_reference(array $rows): array
{
    return array_map(unserialize(...), $rows);
}

function unpacked_after_comment(string $raw): mixed
{
    return unserialize(/** options included **/ ...[$raw, ['allowed_classes' => false]]);
}

$state = unserialize($_POST['state'], $options);
