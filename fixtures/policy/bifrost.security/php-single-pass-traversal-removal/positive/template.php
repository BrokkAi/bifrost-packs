<?php
$page = str_replace('../', '', $_GET['page']);
include 'pages/' . $page . '.php';
?>
<img src="/img/<?= htmlspecialchars(str_replace('../', '', $_GET['image'])) ?>">
<?= str_replace('../', '', basename($folder) . '/' . $name) ?>
