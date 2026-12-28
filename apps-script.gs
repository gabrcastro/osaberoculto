// Propriedades do script: CHAVE (senha sua) e DOC_ID (id do documento)
function doPost(e) {
  const props = PropertiesService.getScriptProperties();
  const resposta = o => ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
  try {
    const d = JSON.parse(e.postData.contents);
    if (!props.getProperty('CHAVE') || d.chave !== props.getProperty('CHAVE')) return resposta({ok:false, erro:'chave incorreta'});
    DocumentApp.openById(props.getProperty('DOC_ID')).getBody().appendParagraph(d.texto);
    return resposta({ok:true});
  } catch (err) {
    return resposta({ok:false, erro:String(err)});
  }
}
