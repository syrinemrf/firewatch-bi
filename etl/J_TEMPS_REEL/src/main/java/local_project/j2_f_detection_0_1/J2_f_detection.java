// ============================================================================
//
// Copyright (c) 2006-2015, Talend SA
//
// Ce code source a été automatiquement généré par_Talend Open Studio for Data Integration
// / Soumis à la Licence Apache, Version 2.0 (la "Licence") ;
// votre utilisation de ce fichier doit respecter les termes de la Licence.
// Vous pouvez obtenir une copie de la Licence sur
// http://www.apache.org/licenses/LICENSE-2.0
// 
// Sauf lorsqu'explicitement prévu par la loi en vigueur ou accepté par écrit, le logiciel
// distribué sous la Licence est distribué "TEL QUEL",
// SANS GARANTIE OU CONDITION D'AUCUNE SORTE, expresse ou implicite.
// Consultez la Licence pour connaître la terminologie spécifique régissant les autorisations et
// les limites prévues par la Licence.


package local_project.j2_f_detection_0_1;

import routines.Numeric;
import routines.DataOperation;
import routines.TalendDataGenerator;
import routines.TalendStringUtil;
import routines.TalendString;
import routines.FireRoutines;
import routines.StringHandling;
import routines.Relational;
import routines.TalendDate;
import routines.Mathematical;
import routines.system.*;
import routines.system.api.*;
import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;
import java.math.BigDecimal;
import java.io.ByteArrayOutputStream;
import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.ObjectOutputStream;
import java.io.ObjectInputStream;
import java.io.IOException;
import java.util.Comparator;
 





@SuppressWarnings("unused")

/**
 * Job: J2_f_detection Purpose: <br>
 * Description:  <br>
 * @author user@talend.com
 * @version 8.0.1.20211109_1610
 * @status 
 */
public class J2_f_detection implements TalendJob {

protected static void logIgnoredError(String message, Throwable cause) {
       System.err.println(message);
       if (cause != null) {
               cause.printStackTrace();
       }

}


	public final Object obj = new Object();

	// for transmiting parameters purpose
	private Object valueObject = null;

	public Object getValueObject() {
		return this.valueObject;
	}

	public void setValueObject(Object valueObject) {
		this.valueObject = valueObject;
	}
	
	private final static String defaultCharset = java.nio.charset.Charset.defaultCharset().name();

	
	private final static String utf8Charset = "UTF-8";
	//contains type for every context property
	public class PropertiesWithType extends java.util.Properties {
		private static final long serialVersionUID = 1L;
		private java.util.Map<String,String> propertyTypes = new java.util.HashMap<>();
		
		public PropertiesWithType(java.util.Properties properties){
			super(properties);
		}
		public PropertiesWithType(){
			super();
		}
		
		public void setContextType(String key, String type) {
			propertyTypes.put(key,type);
		}
	
		public String getContextType(String key) {
			return propertyTypes.get(key);
		}
	}
	
	// create and load default properties
	private java.util.Properties defaultProps = new java.util.Properties();
	// create application properties with default
	public class ContextProperties extends PropertiesWithType {

		private static final long serialVersionUID = 1L;

		public ContextProperties(java.util.Properties properties){
			super(properties);
		}
		public ContextProperties(){
			super();
		}

		public void synchronizeContext(){
			
			if(firewatch_pg_Server != null){
				
					this.setProperty("firewatch_pg_Server", firewatch_pg_Server.toString());
				
			}
			
			if(firewatch_pg_Schema != null){
				
					this.setProperty("firewatch_pg_Schema", firewatch_pg_Schema.toString());
				
			}
			
			if(firewatch_pg_AdditionalParams != null){
				
					this.setProperty("firewatch_pg_AdditionalParams", firewatch_pg_AdditionalParams.toString());
				
			}
			
			if(firewatch_pg_Password != null){
				
					this.setProperty("firewatch_pg_Password", firewatch_pg_Password.toString());
				
			}
			
			if(firewatch_pg_Login != null){
				
					this.setProperty("firewatch_pg_Login", firewatch_pg_Login.toString());
				
			}
			
			if(firewatch_pg_Port != null){
				
					this.setProperty("firewatch_pg_Port", firewatch_pg_Port.toString());
				
			}
			
			if(firewatch_pg_Database != null){
				
					this.setProperty("firewatch_pg_Database", firewatch_pg_Database.toString());
				
			}
			
			if(db_host != null){
				
					this.setProperty("db_host", db_host.toString());
				
			}
			
			if(db_name != null){
				
					this.setProperty("db_name", db_name.toString());
				
			}
			
			if(db_pass != null){
				
					this.setProperty("db_pass", db_pass.toString());
				
			}
			
			if(db_port != null){
				
					this.setProperty("db_port", db_port.toString());
				
			}
			
			if(db_user != null){
				
					this.setProperty("db_user", db_user.toString());
				
			}
			
			if(dossier_geo != null){
				
					this.setProperty("dossier_geo", dossier_geo.toString());
				
			}
			
			if(dossier_meteo != null){
				
					this.setProperty("dossier_meteo", dossier_meteo.toString());
				
			}
			
			if(dossier_nasa != null){
				
					this.setProperty("dossier_nasa", dossier_nasa.toString());
				
			}
			
			if(masque_test != null){
				
					this.setProperty("masque_test", masque_test.toString());
				
			}
			
			if(max_lignes != null){
				
					this.setProperty("max_lignes", max_lignes.toString());
				
			}
			
		}
		
		//if the stored or passed value is "<TALEND_NULL>" string, it mean null
		public String getStringValue(String key) {
			String origin_value = this.getProperty(key);
			if(NULL_VALUE_EXPRESSION_IN_COMMAND_STRING_FOR_CHILD_JOB_ONLY.equals(origin_value)) {
				return null;
			}
			return origin_value;
		}

public String firewatch_pg_Server;
public String getFirewatch_pg_Server(){
	return this.firewatch_pg_Server;
}
public String firewatch_pg_Schema;
public String getFirewatch_pg_Schema(){
	return this.firewatch_pg_Schema;
}
public String firewatch_pg_AdditionalParams;
public String getFirewatch_pg_AdditionalParams(){
	return this.firewatch_pg_AdditionalParams;
}
public java.lang.String firewatch_pg_Password;
public java.lang.String getFirewatch_pg_Password(){
	return this.firewatch_pg_Password;
}
public String firewatch_pg_Login;
public String getFirewatch_pg_Login(){
	return this.firewatch_pg_Login;
}
public String firewatch_pg_Port;
public String getFirewatch_pg_Port(){
	return this.firewatch_pg_Port;
}
public String firewatch_pg_Database;
public String getFirewatch_pg_Database(){
	return this.firewatch_pg_Database;
}
public String db_host;
public String getDb_host(){
	return this.db_host;
}
public String db_name;
public String getDb_name(){
	return this.db_name;
}
public String db_pass;
public String getDb_pass(){
	return this.db_pass;
}
public String db_port;
public String getDb_port(){
	return this.db_port;
}
public String db_user;
public String getDb_user(){
	return this.db_user;
}
public String dossier_geo;
public String getDossier_geo(){
	return this.dossier_geo;
}
public String dossier_meteo;
public String getDossier_meteo(){
	return this.dossier_meteo;
}
public String dossier_nasa;
public String getDossier_nasa(){
	return this.dossier_nasa;
}
public String masque_test;
public String getMasque_test(){
	return this.masque_test;
}
public Integer max_lignes;
public Integer getMax_lignes(){
	return this.max_lignes;
}
	}
	protected ContextProperties context = new ContextProperties(); // will be instanciated by MS.
	public ContextProperties getContext() {
		return this.context;
	}
	private final String jobVersion = "0.1";
	private final String jobName = "J2_f_detection";
	private final String projectName = "LOCAL_PROJECT";
	public Integer errorCode = null;
	private String currentComponent = "";
	
		private final java.util.Map<String, Object> globalMap = new java.util.HashMap<String, Object>();
        private final static java.util.Map<String, Object> junitGlobalMap = new java.util.HashMap<String, Object>();
	
		private final java.util.Map<String, Long> start_Hash = new java.util.HashMap<String, Long>();
		private final java.util.Map<String, Long> end_Hash = new java.util.HashMap<String, Long>();
		private final java.util.Map<String, Boolean> ok_Hash = new java.util.HashMap<String, Boolean>();
		public  final java.util.List<String[]> globalBuffer = new java.util.ArrayList<String[]>();
	

private RunStat runStat = new RunStat();

	// OSGi DataSource
	private final static String KEY_DB_DATASOURCES = "KEY_DB_DATASOURCES";
	
	private final static String KEY_DB_DATASOURCES_RAW = "KEY_DB_DATASOURCES_RAW";

	public void setDataSources(java.util.Map<String, javax.sql.DataSource> dataSources) {
		java.util.Map<String, routines.system.TalendDataSource> talendDataSources = new java.util.HashMap<String, routines.system.TalendDataSource>();
		for (java.util.Map.Entry<String, javax.sql.DataSource> dataSourceEntry : dataSources.entrySet()) {
			talendDataSources.put(dataSourceEntry.getKey(), new routines.system.TalendDataSource(dataSourceEntry.getValue()));
		}
		globalMap.put(KEY_DB_DATASOURCES, talendDataSources);
		globalMap.put(KEY_DB_DATASOURCES_RAW, new java.util.HashMap<String, javax.sql.DataSource>(dataSources));
	}
	
	public void setDataSourceReferences(List serviceReferences) throws Exception{
		
		java.util.Map<String, routines.system.TalendDataSource> talendDataSources = new java.util.HashMap<String, routines.system.TalendDataSource>();
		java.util.Map<String, javax.sql.DataSource> dataSources = new java.util.HashMap<String, javax.sql.DataSource>();
		
		for (java.util.Map.Entry<String, javax.sql.DataSource> entry : BundleUtils.getServices(serviceReferences,  javax.sql.DataSource.class).entrySet()) {
                    dataSources.put(entry.getKey(), entry.getValue());
                    talendDataSources.put(entry.getKey(), new routines.system.TalendDataSource(entry.getValue()));
		}

		globalMap.put(KEY_DB_DATASOURCES, talendDataSources);
		globalMap.put(KEY_DB_DATASOURCES_RAW, new java.util.HashMap<String, javax.sql.DataSource>(dataSources));
	}


private final java.io.ByteArrayOutputStream baos = new java.io.ByteArrayOutputStream();
private final java.io.PrintStream errorMessagePS = new java.io.PrintStream(new java.io.BufferedOutputStream(baos));

public String getExceptionStackTrace() {
	if ("failure".equals(this.getStatus())) {
		errorMessagePS.flush();
		return baos.toString();
	}
	return null;
}

private Exception exception;

public Exception getException() {
	if ("failure".equals(this.getStatus())) {
		return this.exception;
	}
	return null;
}

private class TalendException extends Exception {

	private static final long serialVersionUID = 1L;

	private java.util.Map<String, Object> globalMap = null;
	private Exception e = null;
	private String currentComponent = null;
	private String virtualComponentName = null;
	
	public void setVirtualComponentName (String virtualComponentName){
		this.virtualComponentName = virtualComponentName;
	}

	private TalendException(Exception e, String errorComponent, final java.util.Map<String, Object> globalMap) {
		this.currentComponent= errorComponent;
		this.globalMap = globalMap;
		this.e = e;
	}

	public Exception getException() {
		return this.e;
	}

	public String getCurrentComponent() {
		return this.currentComponent;
	}

	
    public String getExceptionCauseMessage(Exception e){
        Throwable cause = e;
        String message = null;
        int i = 10;
        while (null != cause && 0 < i--) {
            message = cause.getMessage();
            if (null == message) {
                cause = cause.getCause();
            } else {
                break;          
            }
        }
        if (null == message) {
            message = e.getClass().getName();
        }   
        return message;
    }

	@Override
	public void printStackTrace() {
		if (!(e instanceof TalendException || e instanceof TDieException)) {
			if(virtualComponentName!=null && currentComponent.indexOf(virtualComponentName+"_")==0){
				globalMap.put(virtualComponentName+"_ERROR_MESSAGE",getExceptionCauseMessage(e));
			}
			globalMap.put(currentComponent+"_ERROR_MESSAGE",getExceptionCauseMessage(e));
			System.err.println("Exception in component " + currentComponent + " (" + jobName + ")");
		}
		if (!(e instanceof TDieException)) {
			if(e instanceof TalendException){
				e.printStackTrace();
			} else {
				e.printStackTrace();
				e.printStackTrace(errorMessagePS);
				J2_f_detection.this.exception = e;
			}
		}
		if (!(e instanceof TalendException)) {
		try {
			for (java.lang.reflect.Method m : this.getClass().getEnclosingClass().getMethods()) {
				if (m.getName().compareTo(currentComponent + "_error") == 0) {
					m.invoke(J2_f_detection.this, new Object[] { e , currentComponent, globalMap});
					break;
				}
			}

			if(!(e instanceof TDieException)){
			}
		} catch (Exception e) {
			this.e.printStackTrace();
		}
		}
	}
}

			public void tDBRow_1_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBRow_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBInput_1_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tMap_1_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tUniqRow_1_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tMap_2_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBOutput_2_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBOutput_4_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tMap_3_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBOutput_3_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBOutput_1_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBRow_2_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBRow_2_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBInput_2_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBInput_3_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tAdvancedHash_row4_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tAdvancedHash_row5_error(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {
				
				end_Hash.put(errorComponent, System.currentTimeMillis());
				
				status = "failure";
				
					tDBInput_1_onSubJobError(exception, errorComponent, globalMap);
			}
			
			public void tDBRow_1_onSubJobError(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {

resumeUtil.addLog("SYSTEM_LOG", "NODE:"+ errorComponent, "", Thread.currentThread().getId()+ "", "FATAL", "", exception.getMessage(), ResumeUtil.getExceptionStackTrace(exception),"");

			}
			public void tDBInput_1_onSubJobError(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {

resumeUtil.addLog("SYSTEM_LOG", "NODE:"+ errorComponent, "", Thread.currentThread().getId()+ "", "FATAL", "", exception.getMessage(), ResumeUtil.getExceptionStackTrace(exception),"");

			}
			public void tDBRow_2_onSubJobError(Exception exception, String errorComponent, final java.util.Map<String, Object> globalMap) throws TalendException {

resumeUtil.addLog("SYSTEM_LOG", "NODE:"+ errorComponent, "", Thread.currentThread().getId()+ "", "FATAL", "", exception.getMessage(), ResumeUtil.getExceptionStackTrace(exception),"");

			}
	





public void tDBRow_1Process(final java.util.Map<String, Object> globalMap) throws TalendException {
	globalMap.put("tDBRow_1_SUBPROCESS_STATE", 0);

 final boolean execStat = this.execStat;
	
		String iterateId = "";
	
	
	String currentComponent = "";
	java.util.Map<String, Object> resourceMap = new java.util.HashMap<String, Object>();

	try {
			// TDI-39566 avoid throwing an useless Exception
			boolean resumeIt = true;
			if (globalResumeTicket == false && resumeEntryMethodName != null) {
				String currentMethodName = new java.lang.Exception().getStackTrace()[0].getMethodName();
				resumeIt = resumeEntryMethodName.equals(currentMethodName);
			}
			if (resumeIt || globalResumeTicket) { //start the resume
				globalResumeTicket = true;



		


	
	/**
	 * [tDBRow_1 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBRow_1", false);
		start_Hash.put("tDBRow_1", System.currentTimeMillis());
		
	
	currentComponent="tDBRow_1";

	
		int tos_count_tDBRow_1 = 0;
		

	java.sql.Connection conn_tDBRow_1 = null;
	String query_tDBRow_1 = "";
	boolean whetherReject_tDBRow_1 = false;
			String driverClass_tDBRow_1 = "org.postgresql.Driver";
		    java.lang.Class jdbcclazz_tDBRow_1 = java.lang.Class.forName(driverClass_tDBRow_1);
		
				String url_tDBRow_1 = "jdbc:postgresql://"+context.firewatch_pg_Server+":"+context.firewatch_pg_Port+"/"+context.firewatch_pg_Database + "?" + context.firewatch_pg_AdditionalParams;
		
					String dbUser_tDBRow_1 = context.firewatch_pg_Login;
	        
            		
            		
            		
	final String decryptedPassword_tDBRow_1 = context.firewatch_pg_Password; 
        		   	
        	        String dbPwd_tDBRow_1 = decryptedPassword_tDBRow_1;
	        
					
			conn_tDBRow_1 = java.sql.DriverManager.getConnection(url_tDBRow_1,dbUser_tDBRow_1,dbPwd_tDBRow_1);
		
        resourceMap.put("conn_tDBRow_1", conn_tDBRow_1);
					if(conn_tDBRow_1.getAutoCommit()) {
						
				conn_tDBRow_1.setAutoCommit(false);
			
					}        
					int commitEvery_tDBRow_1 = 10000;
					int commitCounter_tDBRow_1 = 0;
				
        java.sql.Statement stmt_tDBRow_1 = conn_tDBRow_1.createStatement();
        resourceMap.put("stmt_tDBRow_1", stmt_tDBRow_1);


 



/**
 * [tDBRow_1 begin ] stop
 */
	
	/**
	 * [tDBRow_1 main ] start
	 */

	

	
	
	currentComponent="tDBRow_1";

	

query_tDBRow_1 = "TRUNCATE dwh.f_detection RESTART IDENTITY; DELETE FROM ops.rejet WHERE cible = 'f_detection';";
whetherReject_tDBRow_1 = false;
globalMap.put("tDBRow_1_QUERY",query_tDBRow_1);
try {
		stmt_tDBRow_1.execute(query_tDBRow_1);
		
	} catch (java.lang.Exception e) {
		whetherReject_tDBRow_1 = true;
		
				System.err.print(e.getMessage());
				globalMap.put("tDBRow_1_ERROR_MESSAGE", e.getMessage());
				
	}
	
	if(!whetherReject_tDBRow_1) {
		
	}
	
		commitCounter_tDBRow_1++;
		if(commitEvery_tDBRow_1 <= commitCounter_tDBRow_1) {
			
			conn_tDBRow_1.commit();
			
			commitCounter_tDBRow_1=0;
		}
		

 


	tos_count_tDBRow_1++;

/**
 * [tDBRow_1 main ] stop
 */
	
	/**
	 * [tDBRow_1 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBRow_1";

	

 



/**
 * [tDBRow_1 process_data_begin ] stop
 */
	
	/**
	 * [tDBRow_1 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBRow_1";

	

 



/**
 * [tDBRow_1 process_data_end ] stop
 */
	
	/**
	 * [tDBRow_1 end ] start
	 */

	

	
	
	currentComponent="tDBRow_1";

	

	
        stmt_tDBRow_1.close();
        resourceMap.remove("stmt_tDBRow_1");
    resourceMap.put("statementClosed_tDBRow_1", true);
		if(commitEvery_tDBRow_1>commitCounter_tDBRow_1){

			
			conn_tDBRow_1.commit();
			
	
			commitCounter_tDBRow_1=0;
	
		}
			conn_tDBRow_1.close();
			
			if("com.mysql.cj.jdbc.Driver".equals((String)globalMap.get("driverClass_"))
			    && routines.system.BundleUtils.inOSGi()) {
			        Class.forName("com.mysql.cj.jdbc.AbandonedConnectionCleanupThread").
			            getMethod("checkedShutdown").invoke(null, (Object[]) null);
			}
			
    resourceMap.put("finish_tDBRow_1", true);
 

ok_Hash.put("tDBRow_1", true);
end_Hash.put("tDBRow_1", System.currentTimeMillis());




/**
 * [tDBRow_1 end ] stop
 */
				}//end the resume

				
				    			if(resumeEntryMethodName == null || globalResumeTicket){
				    				resumeUtil.addLog("CHECKPOINT", "CONNECTION:SUBJOB_OK:tDBRow_1:OnSubjobOk", "", Thread.currentThread().getId() + "", "", "", "", "", "");
								}	    				    			
					    	
								if(execStat){    	
									runStat.updateStatOnConnection("OnSubjobOk1", 0, "ok");
								} 
							
							tDBInput_1Process(globalMap); 
						



	
			}catch(java.lang.Exception e){	
				
				TalendException te = new TalendException(e, currentComponent, globalMap);
				
				throw te;
			}catch(java.lang.Error error){	
				
					runStat.stopThreadStat();
				
				throw error;
			}finally{
				
				try{
					
	
	/**
	 * [tDBRow_1 finally ] start
	 */

	

	
	
	currentComponent="tDBRow_1";

	

try {
    if (resourceMap.get("statementClosed_tDBRow_1") == null) {
            java.sql.Statement stmtToClose_tDBRow_1 = null;
            if ((stmtToClose_tDBRow_1 = (java.sql.Statement) resourceMap.remove("stmt_tDBRow_1")) != null) {
                stmtToClose_tDBRow_1.close();
            }
    }
} finally {
        if(resourceMap.get("finish_tDBRow_1") == null){
            java.sql.Connection ctn_tDBRow_1 = null;
            if((ctn_tDBRow_1 = (java.sql.Connection)resourceMap.get("conn_tDBRow_1")) != null){
                try {
                    ctn_tDBRow_1.close();
                } catch (java.sql.SQLException sqlEx_tDBRow_1) {
                    String errorMessage_tDBRow_1 = "failed to close the connection in tDBRow_1 :" + sqlEx_tDBRow_1.getMessage();
                    System.err.println(errorMessage_tDBRow_1);
                }
            }
        }
    }
 



/**
 * [tDBRow_1 finally ] stop
 */
				}catch(java.lang.Exception e){	
					//ignore
				}catch(java.lang.Error error){
					//ignore
				}
				resourceMap = null;
			}
		

		globalMap.put("tDBRow_1_SUBPROCESS_STATE", 1);
	}
	


public static class rejet_dupStruct implements routines.system.IPersistableRow<rejet_dupStruct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String job;

				public String getJob () {
					return this.job;
				}
				
			    public String cible;

				public String getCible () {
					return this.cible;
				}
				
			    public String cause;

				public String getCause () {
					return this.cause;
				}
				
			    public String ligne_brute;

				public String getLigne_brute () {
					return this.ligne_brute;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.job = readString(dis);
					
					this.cible = readString(dis);
					
					this.cause = readString(dis);
					
					this.ligne_brute = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.job = readString(dis);
					
					this.cible = readString(dis);
					
					this.cause = readString(dis);
					
					this.ligne_brute = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.job,dos);
					
					// String
				
						writeString(this.cible,dos);
					
					// String
				
						writeString(this.cause,dos);
					
					// String
				
						writeString(this.ligne_brute,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.job,dos);
					
					// String
				
						writeString(this.cible,dos);
					
					// String
				
						writeString(this.cause,dos);
					
					// String
				
						writeString(this.ligne_brute,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("lot_id="+String.valueOf(lot_id));
		sb.append(",job="+job);
		sb.append(",cible="+cible);
		sb.append(",cause="+cause);
		sb.append(",ligne_brute="+ligne_brute);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(rejet_dupStruct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class faitsStruct implements routines.system.IPersistableRow<faitsStruct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public String detection_nk;

				public String getDetection_nk () {
					return this.detection_nk;
				}
				
			    public Integer date_key;

				public Integer getDate_key () {
					return this.date_key;
				}
				
			    public Integer heure_key;

				public Integer getHeure_key () {
					return this.heure_key;
				}
				
			    public Integer zone_key;

				public Integer getZone_key () {
					return this.zone_key;
				}
				
			    public Integer satellite_key;

				public Integer getSatellite_key () {
					return this.satellite_key;
				}
				
			    public java.util.Date observation_utc;

				public java.util.Date getObservation_utc () {
					return this.observation_utc;
				}
				
			    public Double latitude;

				public Double getLatitude () {
					return this.latitude;
				}
				
			    public Double longitude;

				public Double getLongitude () {
					return this.longitude;
				}
				
			    public Double bright_ti4_k;

				public Double getBright_ti4_k () {
					return this.bright_ti4_k;
				}
				
			    public Double bright_ti5_k;

				public Double getBright_ti5_k () {
					return this.bright_ti5_k;
				}
				
			    public Double scan_km;

				public Double getScan_km () {
					return this.scan_km;
				}
				
			    public Double track_km;

				public Double getTrack_km () {
					return this.track_km;
				}
				
			    public Double frp_mw;

				public Double getFrp_mw () {
					return this.frp_mw;
				}
				
			    public String confiance_code;

				public String getConfiance_code () {
					return this.confiance_code;
				}
				
			    public String confiance_brute;

				public String getConfiance_brute () {
					return this.confiance_brute;
				}
				
			    public String version_produit;

				public String getVersion_produit () {
					return this.version_produit;
				}
				
			    public Integer type_point;

				public Integer getType_point () {
					return this.type_point;
				}
				
			    public String jour_nuit;

				public String getJour_nuit () {
					return this.jour_nuit;
				}
				
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String fichier_brut_uri;

				public String getFichier_brut_uri () {
					return this.fichier_brut_uri;
				}
				
			    public Boolean type_infere;

				public Boolean getType_infere () {
					return this.type_infere;
				}
				
			    public Boolean est_dans_pays;

				public Boolean getEst_dans_pays () {
					return this.est_dans_pays;
				}
				
			    public Integer nombre_detection;

				public Integer getNombre_detection () {
					return this.nombre_detection;
				}
				
			    public Integer est_retenue;

				public Integer getEst_retenue () {
					return this.est_retenue;
				}
				
			    public Double frp_retenue_mw;

				public Double getFrp_retenue_mw () {
					return this.frp_retenue_mw;
				}
				
			    public Integer est_confiance_elevee;

				public Integer getEst_confiance_elevee () {
					return this.est_confiance_elevee;
				}
				
			    public Integer est_saturee;

				public Integer getEst_saturee () {
					return this.est_saturee;
				}
				
			    public Integer est_nuit;

				public Integer getEst_nuit () {
					return this.est_nuit;
				}
				
			    public Double surface_pixel_km2;

				public Double getSurface_pixel_km2 () {
					return this.surface_pixel_km2;
				}
				
			    public Double densite_frp_mw_km2;

				public Double getDensite_frp_mw_km2 () {
					return this.densite_frp_mw_km2;
				}
				
			    public Double ecart_ti4_ti5_k;

				public Double getEcart_ti4_ti5_k () {
					return this.ecart_ti4_ti5_k;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }
	private Integer readInteger(ObjectInputStream dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}
	
	private Integer readInteger(org.jboss.marshalling.Unmarshaller dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}

	private void writeInteger(Integer intNum, ObjectOutputStream dos) throws IOException{
		if(intNum == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeInt(intNum);
    	}
	}
	
	private void writeInteger(Integer intNum, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(intNum == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeInt(intNum);
    	}
	}

	private java.util.Date readDate(ObjectInputStream dis) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(dis.readLong());
		}
		return dateReturn;
	}
	
	private java.util.Date readDate(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = unmarshaller.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(unmarshaller.readLong());
		}
		return dateReturn;
	}

    private void writeDate(java.util.Date date1, ObjectOutputStream dos) throws IOException{
		if(date1 == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeLong(date1.getTime());
    	}
    }
    
    private void writeDate(java.util.Date date1, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(date1 == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeLong(date1.getTime());
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.detection_nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
						this.zone_key = readInteger(dis);
					
						this.satellite_key = readInteger(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.detection_nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
						this.zone_key = readInteger(dis);
					
						this.satellite_key = readInteger(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// String
				
						writeString(this.detection_nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// Integer
				
						writeInteger(this.zone_key,dos);
					
					// Integer
				
						writeInteger(this.satellite_key,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// String
				
						writeString(this.detection_nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// Integer
				
						writeInteger(this.zone_key,dos);
					
					// Integer
				
						writeInteger(this.satellite_key,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("detection_nk="+detection_nk);
		sb.append(",date_key="+String.valueOf(date_key));
		sb.append(",heure_key="+String.valueOf(heure_key));
		sb.append(",zone_key="+String.valueOf(zone_key));
		sb.append(",satellite_key="+String.valueOf(satellite_key));
		sb.append(",observation_utc="+String.valueOf(observation_utc));
		sb.append(",latitude="+String.valueOf(latitude));
		sb.append(",longitude="+String.valueOf(longitude));
		sb.append(",bright_ti4_k="+String.valueOf(bright_ti4_k));
		sb.append(",bright_ti5_k="+String.valueOf(bright_ti5_k));
		sb.append(",scan_km="+String.valueOf(scan_km));
		sb.append(",track_km="+String.valueOf(track_km));
		sb.append(",frp_mw="+String.valueOf(frp_mw));
		sb.append(",confiance_code="+confiance_code);
		sb.append(",confiance_brute="+confiance_brute);
		sb.append(",version_produit="+version_produit);
		sb.append(",type_point="+String.valueOf(type_point));
		sb.append(",jour_nuit="+jour_nuit);
		sb.append(",lot_id="+String.valueOf(lot_id));
		sb.append(",fichier_brut_uri="+fichier_brut_uri);
		sb.append(",type_infere="+String.valueOf(type_infere));
		sb.append(",est_dans_pays="+String.valueOf(est_dans_pays));
		sb.append(",nombre_detection="+String.valueOf(nombre_detection));
		sb.append(",est_retenue="+String.valueOf(est_retenue));
		sb.append(",frp_retenue_mw="+String.valueOf(frp_retenue_mw));
		sb.append(",est_confiance_elevee="+String.valueOf(est_confiance_elevee));
		sb.append(",est_saturee="+String.valueOf(est_saturee));
		sb.append(",est_nuit="+String.valueOf(est_nuit));
		sb.append(",surface_pixel_km2="+String.valueOf(surface_pixel_km2));
		sb.append(",densite_frp_mw_km2="+String.valueOf(densite_frp_mw_km2));
		sb.append(",ecart_ti4_ti5_k="+String.valueOf(ecart_ti4_ti5_k));
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(faitsStruct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class rejet_cleStruct implements routines.system.IPersistableRow<rejet_cleStruct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String job;

				public String getJob () {
					return this.job;
				}
				
			    public String cible;

				public String getCible () {
					return this.cible;
				}
				
			    public String cause;

				public String getCause () {
					return this.cause;
				}
				
			    public String ligne_brute;

				public String getLigne_brute () {
					return this.ligne_brute;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.job = readString(dis);
					
					this.cible = readString(dis);
					
					this.cause = readString(dis);
					
					this.ligne_brute = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.job = readString(dis);
					
					this.cible = readString(dis);
					
					this.cause = readString(dis);
					
					this.ligne_brute = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.job,dos);
					
					// String
				
						writeString(this.cible,dos);
					
					// String
				
						writeString(this.cause,dos);
					
					// String
				
						writeString(this.ligne_brute,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.job,dos);
					
					// String
				
						writeString(this.cible,dos);
					
					// String
				
						writeString(this.cause,dos);
					
					// String
				
						writeString(this.ligne_brute,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("lot_id="+String.valueOf(lot_id));
		sb.append(",job="+job);
		sb.append(",cible="+cible);
		sb.append(",cause="+cause);
		sb.append(",ligne_brute="+ligne_brute);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(rejet_cleStruct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class row3Struct implements routines.system.IPersistableRow<row3Struct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public String nk;

				public String getNk () {
					return this.nk;
				}
				
			    public Integer date_key;

				public Integer getDate_key () {
					return this.date_key;
				}
				
			    public Integer heure_key;

				public Integer getHeure_key () {
					return this.heure_key;
				}
				
			    public String zone_code;

				public String getZone_code () {
					return this.zone_code;
				}
				
			    public String satellite_code;

				public String getSatellite_code () {
					return this.satellite_code;
				}
				
			    public java.util.Date observation_utc;

				public java.util.Date getObservation_utc () {
					return this.observation_utc;
				}
				
			    public Double latitude;

				public Double getLatitude () {
					return this.latitude;
				}
				
			    public Double longitude;

				public Double getLongitude () {
					return this.longitude;
				}
				
			    public Double bright_ti4_k;

				public Double getBright_ti4_k () {
					return this.bright_ti4_k;
				}
				
			    public Double bright_ti5_k;

				public Double getBright_ti5_k () {
					return this.bright_ti5_k;
				}
				
			    public Double scan_km;

				public Double getScan_km () {
					return this.scan_km;
				}
				
			    public Double track_km;

				public Double getTrack_km () {
					return this.track_km;
				}
				
			    public Double frp_mw;

				public Double getFrp_mw () {
					return this.frp_mw;
				}
				
			    public String confiance_code;

				public String getConfiance_code () {
					return this.confiance_code;
				}
				
			    public String confiance_brute;

				public String getConfiance_brute () {
					return this.confiance_brute;
				}
				
			    public String version_produit;

				public String getVersion_produit () {
					return this.version_produit;
				}
				
			    public Integer type_point;

				public Integer getType_point () {
					return this.type_point;
				}
				
			    public String jour_nuit;

				public String getJour_nuit () {
					return this.jour_nuit;
				}
				
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String fichier_brut_uri;

				public String getFichier_brut_uri () {
					return this.fichier_brut_uri;
				}
				
			    public Boolean type_infere;

				public Boolean getType_infere () {
					return this.type_infere;
				}
				
			    public Boolean est_dans_pays;

				public Boolean getEst_dans_pays () {
					return this.est_dans_pays;
				}
				
			    public Integer nombre_detection;

				public Integer getNombre_detection () {
					return this.nombre_detection;
				}
				
			    public Integer est_retenue;

				public Integer getEst_retenue () {
					return this.est_retenue;
				}
				
			    public Double frp_retenue_mw;

				public Double getFrp_retenue_mw () {
					return this.frp_retenue_mw;
				}
				
			    public Integer est_confiance_elevee;

				public Integer getEst_confiance_elevee () {
					return this.est_confiance_elevee;
				}
				
			    public Integer est_saturee;

				public Integer getEst_saturee () {
					return this.est_saturee;
				}
				
			    public Integer est_nuit;

				public Integer getEst_nuit () {
					return this.est_nuit;
				}
				
			    public Double surface_pixel_km2;

				public Double getSurface_pixel_km2 () {
					return this.surface_pixel_km2;
				}
				
			    public Double densite_frp_mw_km2;

				public Double getDensite_frp_mw_km2 () {
					return this.densite_frp_mw_km2;
				}
				
			    public Double ecart_ti4_ti5_k;

				public Double getEcart_ti4_ti5_k () {
					return this.ecart_ti4_ti5_k;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }
	private Integer readInteger(ObjectInputStream dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}
	
	private Integer readInteger(org.jboss.marshalling.Unmarshaller dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}

	private void writeInteger(Integer intNum, ObjectOutputStream dos) throws IOException{
		if(intNum == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeInt(intNum);
    	}
	}
	
	private void writeInteger(Integer intNum, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(intNum == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeInt(intNum);
    	}
	}

	private java.util.Date readDate(ObjectInputStream dis) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(dis.readLong());
		}
		return dateReturn;
	}
	
	private java.util.Date readDate(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = unmarshaller.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(unmarshaller.readLong());
		}
		return dateReturn;
	}

    private void writeDate(java.util.Date date1, ObjectOutputStream dos) throws IOException{
		if(date1 == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeLong(date1.getTime());
    	}
    }
    
    private void writeDate(java.util.Date date1, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(date1 == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeLong(date1.getTime());
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
					this.zone_code = readString(dis);
					
					this.satellite_code = readString(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
					this.zone_code = readString(dis);
					
					this.satellite_code = readString(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// String
				
						writeString(this.nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// String
				
						writeString(this.zone_code,dos);
					
					// String
				
						writeString(this.satellite_code,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// String
				
						writeString(this.nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// String
				
						writeString(this.zone_code,dos);
					
					// String
				
						writeString(this.satellite_code,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("nk="+nk);
		sb.append(",date_key="+String.valueOf(date_key));
		sb.append(",heure_key="+String.valueOf(heure_key));
		sb.append(",zone_code="+zone_code);
		sb.append(",satellite_code="+satellite_code);
		sb.append(",observation_utc="+String.valueOf(observation_utc));
		sb.append(",latitude="+String.valueOf(latitude));
		sb.append(",longitude="+String.valueOf(longitude));
		sb.append(",bright_ti4_k="+String.valueOf(bright_ti4_k));
		sb.append(",bright_ti5_k="+String.valueOf(bright_ti5_k));
		sb.append(",scan_km="+String.valueOf(scan_km));
		sb.append(",track_km="+String.valueOf(track_km));
		sb.append(",frp_mw="+String.valueOf(frp_mw));
		sb.append(",confiance_code="+confiance_code);
		sb.append(",confiance_brute="+confiance_brute);
		sb.append(",version_produit="+version_produit);
		sb.append(",type_point="+String.valueOf(type_point));
		sb.append(",jour_nuit="+jour_nuit);
		sb.append(",lot_id="+String.valueOf(lot_id));
		sb.append(",fichier_brut_uri="+fichier_brut_uri);
		sb.append(",type_infere="+String.valueOf(type_infere));
		sb.append(",est_dans_pays="+String.valueOf(est_dans_pays));
		sb.append(",nombre_detection="+String.valueOf(nombre_detection));
		sb.append(",est_retenue="+String.valueOf(est_retenue));
		sb.append(",frp_retenue_mw="+String.valueOf(frp_retenue_mw));
		sb.append(",est_confiance_elevee="+String.valueOf(est_confiance_elevee));
		sb.append(",est_saturee="+String.valueOf(est_saturee));
		sb.append(",est_nuit="+String.valueOf(est_nuit));
		sb.append(",surface_pixel_km2="+String.valueOf(surface_pixel_km2));
		sb.append(",densite_frp_mw_km2="+String.valueOf(densite_frp_mw_km2));
		sb.append(",ecart_ti4_ti5_k="+String.valueOf(ecart_ti4_ti5_k));
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(row3Struct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class row2Struct implements routines.system.IPersistableRow<row2Struct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public String nk;

				public String getNk () {
					return this.nk;
				}
				
			    public Integer date_key;

				public Integer getDate_key () {
					return this.date_key;
				}
				
			    public Integer heure_key;

				public Integer getHeure_key () {
					return this.heure_key;
				}
				
			    public String zone_code;

				public String getZone_code () {
					return this.zone_code;
				}
				
			    public String satellite_code;

				public String getSatellite_code () {
					return this.satellite_code;
				}
				
			    public java.util.Date observation_utc;

				public java.util.Date getObservation_utc () {
					return this.observation_utc;
				}
				
			    public Double latitude;

				public Double getLatitude () {
					return this.latitude;
				}
				
			    public Double longitude;

				public Double getLongitude () {
					return this.longitude;
				}
				
			    public Double bright_ti4_k;

				public Double getBright_ti4_k () {
					return this.bright_ti4_k;
				}
				
			    public Double bright_ti5_k;

				public Double getBright_ti5_k () {
					return this.bright_ti5_k;
				}
				
			    public Double scan_km;

				public Double getScan_km () {
					return this.scan_km;
				}
				
			    public Double track_km;

				public Double getTrack_km () {
					return this.track_km;
				}
				
			    public Double frp_mw;

				public Double getFrp_mw () {
					return this.frp_mw;
				}
				
			    public String confiance_code;

				public String getConfiance_code () {
					return this.confiance_code;
				}
				
			    public String confiance_brute;

				public String getConfiance_brute () {
					return this.confiance_brute;
				}
				
			    public String version_produit;

				public String getVersion_produit () {
					return this.version_produit;
				}
				
			    public Integer type_point;

				public Integer getType_point () {
					return this.type_point;
				}
				
			    public String jour_nuit;

				public String getJour_nuit () {
					return this.jour_nuit;
				}
				
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String fichier_brut_uri;

				public String getFichier_brut_uri () {
					return this.fichier_brut_uri;
				}
				
			    public Boolean type_infere;

				public Boolean getType_infere () {
					return this.type_infere;
				}
				
			    public Boolean est_dans_pays;

				public Boolean getEst_dans_pays () {
					return this.est_dans_pays;
				}
				
			    public Integer nombre_detection;

				public Integer getNombre_detection () {
					return this.nombre_detection;
				}
				
			    public Integer est_retenue;

				public Integer getEst_retenue () {
					return this.est_retenue;
				}
				
			    public Double frp_retenue_mw;

				public Double getFrp_retenue_mw () {
					return this.frp_retenue_mw;
				}
				
			    public Integer est_confiance_elevee;

				public Integer getEst_confiance_elevee () {
					return this.est_confiance_elevee;
				}
				
			    public Integer est_saturee;

				public Integer getEst_saturee () {
					return this.est_saturee;
				}
				
			    public Integer est_nuit;

				public Integer getEst_nuit () {
					return this.est_nuit;
				}
				
			    public Double surface_pixel_km2;

				public Double getSurface_pixel_km2 () {
					return this.surface_pixel_km2;
				}
				
			    public Double densite_frp_mw_km2;

				public Double getDensite_frp_mw_km2 () {
					return this.densite_frp_mw_km2;
				}
				
			    public Double ecart_ti4_ti5_k;

				public Double getEcart_ti4_ti5_k () {
					return this.ecart_ti4_ti5_k;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }
	private Integer readInteger(ObjectInputStream dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}
	
	private Integer readInteger(org.jboss.marshalling.Unmarshaller dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}

	private void writeInteger(Integer intNum, ObjectOutputStream dos) throws IOException{
		if(intNum == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeInt(intNum);
    	}
	}
	
	private void writeInteger(Integer intNum, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(intNum == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeInt(intNum);
    	}
	}

	private java.util.Date readDate(ObjectInputStream dis) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(dis.readLong());
		}
		return dateReturn;
	}
	
	private java.util.Date readDate(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = unmarshaller.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(unmarshaller.readLong());
		}
		return dateReturn;
	}

    private void writeDate(java.util.Date date1, ObjectOutputStream dos) throws IOException{
		if(date1 == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeLong(date1.getTime());
    	}
    }
    
    private void writeDate(java.util.Date date1, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(date1 == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeLong(date1.getTime());
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
					this.zone_code = readString(dis);
					
					this.satellite_code = readString(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
					this.zone_code = readString(dis);
					
					this.satellite_code = readString(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// String
				
						writeString(this.nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// String
				
						writeString(this.zone_code,dos);
					
					// String
				
						writeString(this.satellite_code,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// String
				
						writeString(this.nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// String
				
						writeString(this.zone_code,dos);
					
					// String
				
						writeString(this.satellite_code,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("nk="+nk);
		sb.append(",date_key="+String.valueOf(date_key));
		sb.append(",heure_key="+String.valueOf(heure_key));
		sb.append(",zone_code="+zone_code);
		sb.append(",satellite_code="+satellite_code);
		sb.append(",observation_utc="+String.valueOf(observation_utc));
		sb.append(",latitude="+String.valueOf(latitude));
		sb.append(",longitude="+String.valueOf(longitude));
		sb.append(",bright_ti4_k="+String.valueOf(bright_ti4_k));
		sb.append(",bright_ti5_k="+String.valueOf(bright_ti5_k));
		sb.append(",scan_km="+String.valueOf(scan_km));
		sb.append(",track_km="+String.valueOf(track_km));
		sb.append(",frp_mw="+String.valueOf(frp_mw));
		sb.append(",confiance_code="+confiance_code);
		sb.append(",confiance_brute="+confiance_brute);
		sb.append(",version_produit="+version_produit);
		sb.append(",type_point="+String.valueOf(type_point));
		sb.append(",jour_nuit="+jour_nuit);
		sb.append(",lot_id="+String.valueOf(lot_id));
		sb.append(",fichier_brut_uri="+fichier_brut_uri);
		sb.append(",type_infere="+String.valueOf(type_infere));
		sb.append(",est_dans_pays="+String.valueOf(est_dans_pays));
		sb.append(",nombre_detection="+String.valueOf(nombre_detection));
		sb.append(",est_retenue="+String.valueOf(est_retenue));
		sb.append(",frp_retenue_mw="+String.valueOf(frp_retenue_mw));
		sb.append(",est_confiance_elevee="+String.valueOf(est_confiance_elevee));
		sb.append(",est_saturee="+String.valueOf(est_saturee));
		sb.append(",est_nuit="+String.valueOf(est_nuit));
		sb.append(",surface_pixel_km2="+String.valueOf(surface_pixel_km2));
		sb.append(",densite_frp_mw_km2="+String.valueOf(densite_frp_mw_km2));
		sb.append(",ecart_ti4_ti5_k="+String.valueOf(ecart_ti4_ti5_k));
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(row2Struct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class valideStruct implements routines.system.IPersistableRow<valideStruct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public String nk;

				public String getNk () {
					return this.nk;
				}
				
			    public Integer date_key;

				public Integer getDate_key () {
					return this.date_key;
				}
				
			    public Integer heure_key;

				public Integer getHeure_key () {
					return this.heure_key;
				}
				
			    public String zone_code;

				public String getZone_code () {
					return this.zone_code;
				}
				
			    public String satellite_code;

				public String getSatellite_code () {
					return this.satellite_code;
				}
				
			    public java.util.Date observation_utc;

				public java.util.Date getObservation_utc () {
					return this.observation_utc;
				}
				
			    public Double latitude;

				public Double getLatitude () {
					return this.latitude;
				}
				
			    public Double longitude;

				public Double getLongitude () {
					return this.longitude;
				}
				
			    public Double bright_ti4_k;

				public Double getBright_ti4_k () {
					return this.bright_ti4_k;
				}
				
			    public Double bright_ti5_k;

				public Double getBright_ti5_k () {
					return this.bright_ti5_k;
				}
				
			    public Double scan_km;

				public Double getScan_km () {
					return this.scan_km;
				}
				
			    public Double track_km;

				public Double getTrack_km () {
					return this.track_km;
				}
				
			    public Double frp_mw;

				public Double getFrp_mw () {
					return this.frp_mw;
				}
				
			    public String confiance_code;

				public String getConfiance_code () {
					return this.confiance_code;
				}
				
			    public String confiance_brute;

				public String getConfiance_brute () {
					return this.confiance_brute;
				}
				
			    public String version_produit;

				public String getVersion_produit () {
					return this.version_produit;
				}
				
			    public Integer type_point;

				public Integer getType_point () {
					return this.type_point;
				}
				
			    public String jour_nuit;

				public String getJour_nuit () {
					return this.jour_nuit;
				}
				
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String fichier_brut_uri;

				public String getFichier_brut_uri () {
					return this.fichier_brut_uri;
				}
				
			    public Boolean type_infere;

				public Boolean getType_infere () {
					return this.type_infere;
				}
				
			    public Boolean est_dans_pays;

				public Boolean getEst_dans_pays () {
					return this.est_dans_pays;
				}
				
			    public Integer nombre_detection;

				public Integer getNombre_detection () {
					return this.nombre_detection;
				}
				
			    public Integer est_retenue;

				public Integer getEst_retenue () {
					return this.est_retenue;
				}
				
			    public Double frp_retenue_mw;

				public Double getFrp_retenue_mw () {
					return this.frp_retenue_mw;
				}
				
			    public Integer est_confiance_elevee;

				public Integer getEst_confiance_elevee () {
					return this.est_confiance_elevee;
				}
				
			    public Integer est_saturee;

				public Integer getEst_saturee () {
					return this.est_saturee;
				}
				
			    public Integer est_nuit;

				public Integer getEst_nuit () {
					return this.est_nuit;
				}
				
			    public Double surface_pixel_km2;

				public Double getSurface_pixel_km2 () {
					return this.surface_pixel_km2;
				}
				
			    public Double densite_frp_mw_km2;

				public Double getDensite_frp_mw_km2 () {
					return this.densite_frp_mw_km2;
				}
				
			    public Double ecart_ti4_ti5_k;

				public Double getEcart_ti4_ti5_k () {
					return this.ecart_ti4_ti5_k;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }
	private Integer readInteger(ObjectInputStream dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}
	
	private Integer readInteger(org.jboss.marshalling.Unmarshaller dis) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
	    	intReturn = dis.readInt();
		}
		return intReturn;
	}

	private void writeInteger(Integer intNum, ObjectOutputStream dos) throws IOException{
		if(intNum == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeInt(intNum);
    	}
	}
	
	private void writeInteger(Integer intNum, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(intNum == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeInt(intNum);
    	}
	}

	private java.util.Date readDate(ObjectInputStream dis) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(dis.readLong());
		}
		return dateReturn;
	}
	
	private java.util.Date readDate(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		java.util.Date dateReturn = null;
        int length = 0;
        length = unmarshaller.readByte();
		if (length == -1) {
			dateReturn = null;
		} else {
	    	dateReturn = new Date(unmarshaller.readLong());
		}
		return dateReturn;
	}

    private void writeDate(java.util.Date date1, ObjectOutputStream dos) throws IOException{
		if(date1 == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeLong(date1.getTime());
    	}
    }
    
    private void writeDate(java.util.Date date1, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(date1 == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeLong(date1.getTime());
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
					this.zone_code = readString(dis);
					
					this.satellite_code = readString(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.nk = readString(dis);
					
						this.date_key = readInteger(dis);
					
						this.heure_key = readInteger(dis);
					
					this.zone_code = readString(dis);
					
					this.satellite_code = readString(dis);
					
					this.observation_utc = readDate(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.latitude = null;
           				} else {
           			    	this.latitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.longitude = null;
           				} else {
           			    	this.longitude = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti4_k = null;
           				} else {
           			    	this.bright_ti4_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.bright_ti5_k = null;
           				} else {
           			    	this.bright_ti5_k = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.scan_km = null;
           				} else {
           			    	this.scan_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.track_km = null;
           				} else {
           			    	this.track_km = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_mw = null;
           				} else {
           			    	this.frp_mw = dis.readDouble();
           				}
					
					this.confiance_code = readString(dis);
					
					this.confiance_brute = readString(dis);
					
					this.version_produit = readString(dis);
					
						this.type_point = readInteger(dis);
					
					this.jour_nuit = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.fichier_brut_uri = readString(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.type_infere = null;
           				} else {
           			    	this.type_infere = dis.readBoolean();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.est_dans_pays = null;
           				} else {
           			    	this.est_dans_pays = dis.readBoolean();
           				}
					
						this.nombre_detection = readInteger(dis);
					
						this.est_retenue = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.frp_retenue_mw = null;
           				} else {
           			    	this.frp_retenue_mw = dis.readDouble();
           				}
					
						this.est_confiance_elevee = readInteger(dis);
					
						this.est_saturee = readInteger(dis);
					
						this.est_nuit = readInteger(dis);
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.surface_pixel_km2 = null;
           				} else {
           			    	this.surface_pixel_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.densite_frp_mw_km2 = null;
           				} else {
           			    	this.densite_frp_mw_km2 = dis.readDouble();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.ecart_ti4_ti5_k = null;
           				} else {
           			    	this.ecart_ti4_ti5_k = dis.readDouble();
           				}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// String
				
						writeString(this.nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// String
				
						writeString(this.zone_code,dos);
					
					// String
				
						writeString(this.satellite_code,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// String
				
						writeString(this.nk,dos);
					
					// Integer
				
						writeInteger(this.date_key,dos);
					
					// Integer
				
						writeInteger(this.heure_key,dos);
					
					// String
				
						writeString(this.zone_code,dos);
					
					// String
				
						writeString(this.satellite_code,dos);
					
					// java.util.Date
				
						writeDate(this.observation_utc,dos);
					
					// Double
				
						if(this.latitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.latitude);
		            	}
					
					// Double
				
						if(this.longitude == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.longitude);
		            	}
					
					// Double
				
						if(this.bright_ti4_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti4_k);
		            	}
					
					// Double
				
						if(this.bright_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.bright_ti5_k);
		            	}
					
					// Double
				
						if(this.scan_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.scan_km);
		            	}
					
					// Double
				
						if(this.track_km == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.track_km);
		            	}
					
					// Double
				
						if(this.frp_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_mw);
		            	}
					
					// String
				
						writeString(this.confiance_code,dos);
					
					// String
				
						writeString(this.confiance_brute,dos);
					
					// String
				
						writeString(this.version_produit,dos);
					
					// Integer
				
						writeInteger(this.type_point,dos);
					
					// String
				
						writeString(this.jour_nuit,dos);
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.fichier_brut_uri,dos);
					
					// Boolean
				
						if(this.type_infere == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.type_infere);
		            	}
					
					// Boolean
				
						if(this.est_dans_pays == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeBoolean(this.est_dans_pays);
		            	}
					
					// Integer
				
						writeInteger(this.nombre_detection,dos);
					
					// Integer
				
						writeInteger(this.est_retenue,dos);
					
					// Double
				
						if(this.frp_retenue_mw == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.frp_retenue_mw);
		            	}
					
					// Integer
				
						writeInteger(this.est_confiance_elevee,dos);
					
					// Integer
				
						writeInteger(this.est_saturee,dos);
					
					// Integer
				
						writeInteger(this.est_nuit,dos);
					
					// Double
				
						if(this.surface_pixel_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.surface_pixel_km2);
		            	}
					
					// Double
				
						if(this.densite_frp_mw_km2 == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.densite_frp_mw_km2);
		            	}
					
					// Double
				
						if(this.ecart_ti4_ti5_k == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeDouble(this.ecart_ti4_ti5_k);
		            	}
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("nk="+nk);
		sb.append(",date_key="+String.valueOf(date_key));
		sb.append(",heure_key="+String.valueOf(heure_key));
		sb.append(",zone_code="+zone_code);
		sb.append(",satellite_code="+satellite_code);
		sb.append(",observation_utc="+String.valueOf(observation_utc));
		sb.append(",latitude="+String.valueOf(latitude));
		sb.append(",longitude="+String.valueOf(longitude));
		sb.append(",bright_ti4_k="+String.valueOf(bright_ti4_k));
		sb.append(",bright_ti5_k="+String.valueOf(bright_ti5_k));
		sb.append(",scan_km="+String.valueOf(scan_km));
		sb.append(",track_km="+String.valueOf(track_km));
		sb.append(",frp_mw="+String.valueOf(frp_mw));
		sb.append(",confiance_code="+confiance_code);
		sb.append(",confiance_brute="+confiance_brute);
		sb.append(",version_produit="+version_produit);
		sb.append(",type_point="+String.valueOf(type_point));
		sb.append(",jour_nuit="+jour_nuit);
		sb.append(",lot_id="+String.valueOf(lot_id));
		sb.append(",fichier_brut_uri="+fichier_brut_uri);
		sb.append(",type_infere="+String.valueOf(type_infere));
		sb.append(",est_dans_pays="+String.valueOf(est_dans_pays));
		sb.append(",nombre_detection="+String.valueOf(nombre_detection));
		sb.append(",est_retenue="+String.valueOf(est_retenue));
		sb.append(",frp_retenue_mw="+String.valueOf(frp_retenue_mw));
		sb.append(",est_confiance_elevee="+String.valueOf(est_confiance_elevee));
		sb.append(",est_saturee="+String.valueOf(est_saturee));
		sb.append(",est_nuit="+String.valueOf(est_nuit));
		sb.append(",surface_pixel_km2="+String.valueOf(surface_pixel_km2));
		sb.append(",densite_frp_mw_km2="+String.valueOf(densite_frp_mw_km2));
		sb.append(",ecart_ti4_ti5_k="+String.valueOf(ecart_ti4_ti5_k));
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(valideStruct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class rejetStruct implements routines.system.IPersistableRow<rejetStruct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String job;

				public String getJob () {
					return this.job;
				}
				
			    public String cible;

				public String getCible () {
					return this.cible;
				}
				
			    public String cause;

				public String getCause () {
					return this.cause;
				}
				
			    public String ligne_brute;

				public String getLigne_brute () {
					return this.ligne_brute;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.job = readString(dis);
					
					this.cible = readString(dis);
					
					this.cause = readString(dis);
					
					this.ligne_brute = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.job = readString(dis);
					
					this.cible = readString(dis);
					
					this.cause = readString(dis);
					
					this.ligne_brute = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.job,dos);
					
					// String
				
						writeString(this.cible,dos);
					
					// String
				
						writeString(this.cause,dos);
					
					// String
				
						writeString(this.ligne_brute,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.job,dos);
					
					// String
				
						writeString(this.cible,dos);
					
					// String
				
						writeString(this.cause,dos);
					
					// String
				
						writeString(this.ligne_brute,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("lot_id="+String.valueOf(lot_id));
		sb.append(",job="+job);
		sb.append(",cible="+cible);
		sb.append(",cause="+cause);
		sb.append(",ligne_brute="+ligne_brute);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(rejetStruct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class row1Struct implements routines.system.IPersistableRow<row1Struct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public Long id;

				public Long getId () {
					return this.id;
				}
				
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String flux;

				public String getFlux () {
					return this.flux;
				}
				
			    public String fichier_source;

				public String getFichier_source () {
					return this.fichier_source;
				}
				
			    public String latitude;

				public String getLatitude () {
					return this.latitude;
				}
				
			    public String longitude;

				public String getLongitude () {
					return this.longitude;
				}
				
			    public String bright_ti4;

				public String getBright_ti4 () {
					return this.bright_ti4;
				}
				
			    public String scan;

				public String getScan () {
					return this.scan;
				}
				
			    public String track;

				public String getTrack () {
					return this.track;
				}
				
			    public String acq_date;

				public String getAcq_date () {
					return this.acq_date;
				}
				
			    public String acq_time;

				public String getAcq_time () {
					return this.acq_time;
				}
				
			    public String satellite;

				public String getSatellite () {
					return this.satellite;
				}
				
			    public String instrument;

				public String getInstrument () {
					return this.instrument;
				}
				
			    public String confidence;

				public String getConfidence () {
					return this.confidence;
				}
				
			    public String version;

				public String getVersion () {
					return this.version;
				}
				
			    public String bright_ti5;

				public String getBright_ti5 () {
					return this.bright_ti5;
				}
				
			    public String frp;

				public String getFrp () {
					return this.frp;
				}
				
			    public String daynight;

				public String getDaynight () {
					return this.daynight;
				}
				
			    public String type;

				public String getType () {
					return this.type;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.id = null;
           				} else {
           			    	this.id = dis.readLong();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.flux = readString(dis);
					
					this.fichier_source = readString(dis);
					
					this.latitude = readString(dis);
					
					this.longitude = readString(dis);
					
					this.bright_ti4 = readString(dis);
					
					this.scan = readString(dis);
					
					this.track = readString(dis);
					
					this.acq_date = readString(dis);
					
					this.acq_time = readString(dis);
					
					this.satellite = readString(dis);
					
					this.instrument = readString(dis);
					
					this.confidence = readString(dis);
					
					this.version = readString(dis);
					
					this.bright_ti5 = readString(dis);
					
					this.frp = readString(dis);
					
					this.daynight = readString(dis);
					
					this.type = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.id = null;
           				} else {
           			    	this.id = dis.readLong();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.flux = readString(dis);
					
					this.fichier_source = readString(dis);
					
					this.latitude = readString(dis);
					
					this.longitude = readString(dis);
					
					this.bright_ti4 = readString(dis);
					
					this.scan = readString(dis);
					
					this.track = readString(dis);
					
					this.acq_date = readString(dis);
					
					this.acq_time = readString(dis);
					
					this.satellite = readString(dis);
					
					this.instrument = readString(dis);
					
					this.confidence = readString(dis);
					
					this.version = readString(dis);
					
					this.bright_ti5 = readString(dis);
					
					this.frp = readString(dis);
					
					this.daynight = readString(dis);
					
					this.type = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// Long
				
						if(this.id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.id);
		            	}
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.flux,dos);
					
					// String
				
						writeString(this.fichier_source,dos);
					
					// String
				
						writeString(this.latitude,dos);
					
					// String
				
						writeString(this.longitude,dos);
					
					// String
				
						writeString(this.bright_ti4,dos);
					
					// String
				
						writeString(this.scan,dos);
					
					// String
				
						writeString(this.track,dos);
					
					// String
				
						writeString(this.acq_date,dos);
					
					// String
				
						writeString(this.acq_time,dos);
					
					// String
				
						writeString(this.satellite,dos);
					
					// String
				
						writeString(this.instrument,dos);
					
					// String
				
						writeString(this.confidence,dos);
					
					// String
				
						writeString(this.version,dos);
					
					// String
				
						writeString(this.bright_ti5,dos);
					
					// String
				
						writeString(this.frp,dos);
					
					// String
				
						writeString(this.daynight,dos);
					
					// String
				
						writeString(this.type,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// Long
				
						if(this.id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.id);
		            	}
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.flux,dos);
					
					// String
				
						writeString(this.fichier_source,dos);
					
					// String
				
						writeString(this.latitude,dos);
					
					// String
				
						writeString(this.longitude,dos);
					
					// String
				
						writeString(this.bright_ti4,dos);
					
					// String
				
						writeString(this.scan,dos);
					
					// String
				
						writeString(this.track,dos);
					
					// String
				
						writeString(this.acq_date,dos);
					
					// String
				
						writeString(this.acq_time,dos);
					
					// String
				
						writeString(this.satellite,dos);
					
					// String
				
						writeString(this.instrument,dos);
					
					// String
				
						writeString(this.confidence,dos);
					
					// String
				
						writeString(this.version,dos);
					
					// String
				
						writeString(this.bright_ti5,dos);
					
					// String
				
						writeString(this.frp,dos);
					
					// String
				
						writeString(this.daynight,dos);
					
					// String
				
						writeString(this.type,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("id="+String.valueOf(id));
		sb.append(",lot_id="+String.valueOf(lot_id));
		sb.append(",flux="+flux);
		sb.append(",fichier_source="+fichier_source);
		sb.append(",latitude="+latitude);
		sb.append(",longitude="+longitude);
		sb.append(",bright_ti4="+bright_ti4);
		sb.append(",scan="+scan);
		sb.append(",track="+track);
		sb.append(",acq_date="+acq_date);
		sb.append(",acq_time="+acq_time);
		sb.append(",satellite="+satellite);
		sb.append(",instrument="+instrument);
		sb.append(",confidence="+confidence);
		sb.append(",version="+version);
		sb.append(",bright_ti5="+bright_ti5);
		sb.append(",frp="+frp);
		sb.append(",daynight="+daynight);
		sb.append(",type="+type);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(row1Struct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}

public static class after_tDBInput_1Struct implements routines.system.IPersistableRow<after_tDBInput_1Struct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];

	
			    public Long id;

				public Long getId () {
					return this.id;
				}
				
			    public Long lot_id;

				public Long getLot_id () {
					return this.lot_id;
				}
				
			    public String flux;

				public String getFlux () {
					return this.flux;
				}
				
			    public String fichier_source;

				public String getFichier_source () {
					return this.fichier_source;
				}
				
			    public String latitude;

				public String getLatitude () {
					return this.latitude;
				}
				
			    public String longitude;

				public String getLongitude () {
					return this.longitude;
				}
				
			    public String bright_ti4;

				public String getBright_ti4 () {
					return this.bright_ti4;
				}
				
			    public String scan;

				public String getScan () {
					return this.scan;
				}
				
			    public String track;

				public String getTrack () {
					return this.track;
				}
				
			    public String acq_date;

				public String getAcq_date () {
					return this.acq_date;
				}
				
			    public String acq_time;

				public String getAcq_time () {
					return this.acq_time;
				}
				
			    public String satellite;

				public String getSatellite () {
					return this.satellite;
				}
				
			    public String instrument;

				public String getInstrument () {
					return this.instrument;
				}
				
			    public String confidence;

				public String getConfidence () {
					return this.confidence;
				}
				
			    public String version;

				public String getVersion () {
					return this.version;
				}
				
			    public String bright_ti5;

				public String getBright_ti5 () {
					return this.bright_ti5;
				}
				
			    public String frp;

				public String getFrp () {
					return this.frp;
				}
				
			    public String daynight;

				public String getDaynight () {
					return this.daynight;
				}
				
			    public String type;

				public String getType () {
					return this.type;
				}
				



	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.id = null;
           				} else {
           			    	this.id = dis.readLong();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.flux = readString(dis);
					
					this.fichier_source = readString(dis);
					
					this.latitude = readString(dis);
					
					this.longitude = readString(dis);
					
					this.bright_ti4 = readString(dis);
					
					this.scan = readString(dis);
					
					this.track = readString(dis);
					
					this.acq_date = readString(dis);
					
					this.acq_time = readString(dis);
					
					this.satellite = readString(dis);
					
					this.instrument = readString(dis);
					
					this.confidence = readString(dis);
					
					this.version = readString(dis);
					
					this.bright_ti5 = readString(dis);
					
					this.frp = readString(dis);
					
					this.daynight = readString(dis);
					
					this.type = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.id = null;
           				} else {
           			    	this.id = dis.readLong();
           				}
					
			            length = dis.readByte();
           				if (length == -1) {
           	    			this.lot_id = null;
           				} else {
           			    	this.lot_id = dis.readLong();
           				}
					
					this.flux = readString(dis);
					
					this.fichier_source = readString(dis);
					
					this.latitude = readString(dis);
					
					this.longitude = readString(dis);
					
					this.bright_ti4 = readString(dis);
					
					this.scan = readString(dis);
					
					this.track = readString(dis);
					
					this.acq_date = readString(dis);
					
					this.acq_time = readString(dis);
					
					this.satellite = readString(dis);
					
					this.instrument = readString(dis);
					
					this.confidence = readString(dis);
					
					this.version = readString(dis);
					
					this.bright_ti5 = readString(dis);
					
					this.frp = readString(dis);
					
					this.daynight = readString(dis);
					
					this.type = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeData(ObjectOutputStream dos) {
        try {

		
					// Long
				
						if(this.id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.id);
		            	}
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.flux,dos);
					
					// String
				
						writeString(this.fichier_source,dos);
					
					// String
				
						writeString(this.latitude,dos);
					
					// String
				
						writeString(this.longitude,dos);
					
					// String
				
						writeString(this.bright_ti4,dos);
					
					// String
				
						writeString(this.scan,dos);
					
					// String
				
						writeString(this.track,dos);
					
					// String
				
						writeString(this.acq_date,dos);
					
					// String
				
						writeString(this.acq_time,dos);
					
					// String
				
						writeString(this.satellite,dos);
					
					// String
				
						writeString(this.instrument,dos);
					
					// String
				
						writeString(this.confidence,dos);
					
					// String
				
						writeString(this.version,dos);
					
					// String
				
						writeString(this.bright_ti5,dos);
					
					// String
				
						writeString(this.frp,dos);
					
					// String
				
						writeString(this.daynight,dos);
					
					// String
				
						writeString(this.type,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// Long
				
						if(this.id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.id);
		            	}
					
					// Long
				
						if(this.lot_id == null) {
			                dos.writeByte(-1);
						} else {
               				dos.writeByte(0);
           			    	dos.writeLong(this.lot_id);
		            	}
					
					// String
				
						writeString(this.flux,dos);
					
					// String
				
						writeString(this.fichier_source,dos);
					
					// String
				
						writeString(this.latitude,dos);
					
					// String
				
						writeString(this.longitude,dos);
					
					// String
				
						writeString(this.bright_ti4,dos);
					
					// String
				
						writeString(this.scan,dos);
					
					// String
				
						writeString(this.track,dos);
					
					// String
				
						writeString(this.acq_date,dos);
					
					// String
				
						writeString(this.acq_time,dos);
					
					// String
				
						writeString(this.satellite,dos);
					
					// String
				
						writeString(this.instrument,dos);
					
					// String
				
						writeString(this.confidence,dos);
					
					// String
				
						writeString(this.version,dos);
					
					// String
				
						writeString(this.bright_ti5,dos);
					
					// String
				
						writeString(this.frp,dos);
					
					// String
				
						writeString(this.daynight,dos);
					
					// String
				
						writeString(this.type,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("id="+String.valueOf(id));
		sb.append(",lot_id="+String.valueOf(lot_id));
		sb.append(",flux="+flux);
		sb.append(",fichier_source="+fichier_source);
		sb.append(",latitude="+latitude);
		sb.append(",longitude="+longitude);
		sb.append(",bright_ti4="+bright_ti4);
		sb.append(",scan="+scan);
		sb.append(",track="+track);
		sb.append(",acq_date="+acq_date);
		sb.append(",acq_time="+acq_time);
		sb.append(",satellite="+satellite);
		sb.append(",instrument="+instrument);
		sb.append(",confidence="+confidence);
		sb.append(",version="+version);
		sb.append(",bright_ti5="+bright_ti5);
		sb.append(",frp="+frp);
		sb.append(",daynight="+daynight);
		sb.append(",type="+type);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(after_tDBInput_1Struct other) {

		int returnValue = -1;
		
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}
public void tDBInput_1Process(final java.util.Map<String, Object> globalMap) throws TalendException {
	globalMap.put("tDBInput_1_SUBPROCESS_STATE", 0);

 final boolean execStat = this.execStat;
	
		String iterateId = "";
	
	
	String currentComponent = "";
	java.util.Map<String, Object> resourceMap = new java.util.HashMap<String, Object>();

	try {
			// TDI-39566 avoid throwing an useless Exception
			boolean resumeIt = true;
			if (globalResumeTicket == false && resumeEntryMethodName != null) {
				String currentMethodName = new java.lang.Exception().getStackTrace()[0].getMethodName();
				resumeIt = resumeEntryMethodName.equals(currentMethodName);
			}
			if (resumeIt || globalResumeTicket) { //start the resume
				globalResumeTicket = true;


		tDBInput_2Process(globalMap);
		tDBInput_3Process(globalMap);

		row1Struct row1 = new row1Struct();
valideStruct valide = new valideStruct();
row3Struct row3 = new row3Struct();
faitsStruct faits = new faitsStruct();
rejet_cleStruct rejet_cle = new rejet_cleStruct();
row2Struct row2 = new row2Struct();
rejet_dupStruct rejet_dup = new rejet_dupStruct();
rejetStruct rejet = new rejetStruct();







	
	/**
	 * [tDBOutput_2 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBOutput_2", false);
		start_Hash.put("tDBOutput_2", System.currentTimeMillis());
		
	
	currentComponent="tDBOutput_2";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"faits");
					}
				
		int tos_count_tDBOutput_2 = 0;
		





String dbschema_tDBOutput_2 = null;
	dbschema_tDBOutput_2 = "dwh";
	

String tableName_tDBOutput_2 = null;
if(dbschema_tDBOutput_2 == null || dbschema_tDBOutput_2.trim().length() == 0) {
	tableName_tDBOutput_2 = ("f_detection");
} else {
	tableName_tDBOutput_2 = dbschema_tDBOutput_2 + "\".\"" + ("f_detection");
}


int nb_line_tDBOutput_2 = 0;
int nb_line_update_tDBOutput_2 = 0;
int nb_line_inserted_tDBOutput_2 = 0;
int nb_line_deleted_tDBOutput_2 = 0;
int nb_line_rejected_tDBOutput_2 = 0;

int deletedCount_tDBOutput_2=0;
int updatedCount_tDBOutput_2=0;
int insertedCount_tDBOutput_2=0;
int rowsToCommitCount_tDBOutput_2=0;
int rejectedCount_tDBOutput_2=0;

boolean whetherReject_tDBOutput_2 = false;

java.sql.Connection conn_tDBOutput_2 = null;
String dbUser_tDBOutput_2 = null;

	
    java.lang.Class.forName("org.postgresql.Driver");
    
        String url_tDBOutput_2 = "jdbc:postgresql://"+context.firewatch_pg_Server+":"+context.firewatch_pg_Port+"/"+context.firewatch_pg_Database;
    dbUser_tDBOutput_2 = context.firewatch_pg_Login;

	final String decryptedPassword_tDBOutput_2 = context.firewatch_pg_Password; 

    String dbPwd_tDBOutput_2 = decryptedPassword_tDBOutput_2;

    conn_tDBOutput_2 = java.sql.DriverManager.getConnection(url_tDBOutput_2,dbUser_tDBOutput_2,dbPwd_tDBOutput_2);
	
	resourceMap.put("conn_tDBOutput_2", conn_tDBOutput_2);
        conn_tDBOutput_2.setAutoCommit(false);
        int commitEvery_tDBOutput_2 = 10000;
        int commitCounter_tDBOutput_2 = 0;


   int batchSize_tDBOutput_2 = 10000;
   int batchSizeCounter_tDBOutput_2=0;

int count_tDBOutput_2=0;
	    String insert_tDBOutput_2 = "INSERT INTO \"" + tableName_tDBOutput_2 + "\" (\"detection_nk\",\"date_key\",\"heure_key\",\"zone_key\",\"satellite_key\",\"observation_utc\",\"latitude\",\"longitude\",\"bright_ti4_k\",\"bright_ti5_k\",\"scan_km\",\"track_km\",\"frp_mw\",\"confiance_code\",\"confiance_brute\",\"version_produit\",\"type_point\",\"jour_nuit\",\"lot_id\",\"fichier_brut_uri\",\"type_infere\",\"est_dans_pays\",\"nombre_detection\",\"est_retenue\",\"frp_retenue_mw\",\"est_confiance_elevee\",\"est_saturee\",\"est_nuit\",\"surface_pixel_km2\",\"densite_frp_mw_km2\",\"ecart_ti4_ti5_k\") VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)";
	    
	    java.sql.PreparedStatement pstmt_tDBOutput_2 = conn_tDBOutput_2.prepareStatement(insert_tDBOutput_2);
	    resourceMap.put("pstmt_tDBOutput_2", pstmt_tDBOutput_2);
	    

 



/**
 * [tDBOutput_2 begin ] stop
 */




	
	/**
	 * [tDBOutput_4 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBOutput_4", false);
		start_Hash.put("tDBOutput_4", System.currentTimeMillis());
		
	
	currentComponent="tDBOutput_4";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"rejet_cle");
					}
				
		int tos_count_tDBOutput_4 = 0;
		





String dbschema_tDBOutput_4 = null;
	dbschema_tDBOutput_4 = "ops";
	

String tableName_tDBOutput_4 = null;
if(dbschema_tDBOutput_4 == null || dbschema_tDBOutput_4.trim().length() == 0) {
	tableName_tDBOutput_4 = ("rejet");
} else {
	tableName_tDBOutput_4 = dbschema_tDBOutput_4 + "\".\"" + ("rejet");
}


int nb_line_tDBOutput_4 = 0;
int nb_line_update_tDBOutput_4 = 0;
int nb_line_inserted_tDBOutput_4 = 0;
int nb_line_deleted_tDBOutput_4 = 0;
int nb_line_rejected_tDBOutput_4 = 0;

int deletedCount_tDBOutput_4=0;
int updatedCount_tDBOutput_4=0;
int insertedCount_tDBOutput_4=0;
int rowsToCommitCount_tDBOutput_4=0;
int rejectedCount_tDBOutput_4=0;

boolean whetherReject_tDBOutput_4 = false;

java.sql.Connection conn_tDBOutput_4 = null;
String dbUser_tDBOutput_4 = null;

	
    java.lang.Class.forName("org.postgresql.Driver");
    
        String url_tDBOutput_4 = "jdbc:postgresql://"+context.firewatch_pg_Server+":"+context.firewatch_pg_Port+"/"+context.firewatch_pg_Database;
    dbUser_tDBOutput_4 = context.firewatch_pg_Login;

	final String decryptedPassword_tDBOutput_4 = context.firewatch_pg_Password; 

    String dbPwd_tDBOutput_4 = decryptedPassword_tDBOutput_4;

    conn_tDBOutput_4 = java.sql.DriverManager.getConnection(url_tDBOutput_4,dbUser_tDBOutput_4,dbPwd_tDBOutput_4);
	
	resourceMap.put("conn_tDBOutput_4", conn_tDBOutput_4);
        conn_tDBOutput_4.setAutoCommit(false);
        int commitEvery_tDBOutput_4 = 10000;
        int commitCounter_tDBOutput_4 = 0;


   int batchSize_tDBOutput_4 = 10000;
   int batchSizeCounter_tDBOutput_4=0;

int count_tDBOutput_4=0;
	    String insert_tDBOutput_4 = "INSERT INTO \"" + tableName_tDBOutput_4 + "\" (\"lot_id\",\"job\",\"cible\",\"cause\",\"ligne_brute\") VALUES (?,?,?,?,?)";
	    
	    java.sql.PreparedStatement pstmt_tDBOutput_4 = conn_tDBOutput_4.prepareStatement(insert_tDBOutput_4);
	    resourceMap.put("pstmt_tDBOutput_4", pstmt_tDBOutput_4);
	    

 



/**
 * [tDBOutput_4 begin ] stop
 */



	
	/**
	 * [tMap_2 begin ] start
	 */

	

	
		
		ok_Hash.put("tMap_2", false);
		start_Hash.put("tMap_2", System.currentTimeMillis());
		
	
	currentComponent="tMap_2";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"row3");
					}
				
		int tos_count_tMap_2 = 0;
		




// ###############################
// # Lookup's keys initialization
	
		org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row4Struct> tHash_Lookup_row4 = (org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row4Struct>) 
				((org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row4Struct>) 
					globalMap.get( "tHash_Lookup_row4" ))
					;					
					
	

row4Struct row4HashKey = new row4Struct();
row4Struct row4Default = new row4Struct();
	
		org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row5Struct> tHash_Lookup_row5 = (org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row5Struct>) 
				((org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row5Struct>) 
					globalMap.get( "tHash_Lookup_row5" ))
					;					
					
	

row5Struct row5HashKey = new row5Struct();
row5Struct row5Default = new row5Struct();
// ###############################        

// ###############################
// # Vars initialization
class  Var__tMap_2__Struct  {
}
Var__tMap_2__Struct Var__tMap_2 = new Var__tMap_2__Struct();
// ###############################

// ###############################
// # Outputs initialization
faitsStruct faits_tmp = new faitsStruct();
rejet_cleStruct rejet_cle_tmp = new rejet_cleStruct();
// ###############################

        
        



        









 



/**
 * [tMap_2 begin ] stop
 */





	
	/**
	 * [tDBOutput_3 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBOutput_3", false);
		start_Hash.put("tDBOutput_3", System.currentTimeMillis());
		
	
	currentComponent="tDBOutput_3";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"rejet_dup");
					}
				
		int tos_count_tDBOutput_3 = 0;
		





String dbschema_tDBOutput_3 = null;
	dbschema_tDBOutput_3 = "ops";
	

String tableName_tDBOutput_3 = null;
if(dbschema_tDBOutput_3 == null || dbschema_tDBOutput_3.trim().length() == 0) {
	tableName_tDBOutput_3 = ("rejet");
} else {
	tableName_tDBOutput_3 = dbschema_tDBOutput_3 + "\".\"" + ("rejet");
}


int nb_line_tDBOutput_3 = 0;
int nb_line_update_tDBOutput_3 = 0;
int nb_line_inserted_tDBOutput_3 = 0;
int nb_line_deleted_tDBOutput_3 = 0;
int nb_line_rejected_tDBOutput_3 = 0;

int deletedCount_tDBOutput_3=0;
int updatedCount_tDBOutput_3=0;
int insertedCount_tDBOutput_3=0;
int rowsToCommitCount_tDBOutput_3=0;
int rejectedCount_tDBOutput_3=0;

boolean whetherReject_tDBOutput_3 = false;

java.sql.Connection conn_tDBOutput_3 = null;
String dbUser_tDBOutput_3 = null;

	
    java.lang.Class.forName("org.postgresql.Driver");
    
        String url_tDBOutput_3 = "jdbc:postgresql://"+context.firewatch_pg_Server+":"+context.firewatch_pg_Port+"/"+context.firewatch_pg_Database;
    dbUser_tDBOutput_3 = context.firewatch_pg_Login;

	final String decryptedPassword_tDBOutput_3 = context.firewatch_pg_Password; 

    String dbPwd_tDBOutput_3 = decryptedPassword_tDBOutput_3;

    conn_tDBOutput_3 = java.sql.DriverManager.getConnection(url_tDBOutput_3,dbUser_tDBOutput_3,dbPwd_tDBOutput_3);
	
	resourceMap.put("conn_tDBOutput_3", conn_tDBOutput_3);
        conn_tDBOutput_3.setAutoCommit(false);
        int commitEvery_tDBOutput_3 = 10000;
        int commitCounter_tDBOutput_3 = 0;


   int batchSize_tDBOutput_3 = 10000;
   int batchSizeCounter_tDBOutput_3=0;

int count_tDBOutput_3=0;
	    String insert_tDBOutput_3 = "INSERT INTO \"" + tableName_tDBOutput_3 + "\" (\"lot_id\",\"job\",\"cible\",\"cause\",\"ligne_brute\") VALUES (?,?,?,?,?)";
	    
	    java.sql.PreparedStatement pstmt_tDBOutput_3 = conn_tDBOutput_3.prepareStatement(insert_tDBOutput_3);
	    resourceMap.put("pstmt_tDBOutput_3", pstmt_tDBOutput_3);
	    

 



/**
 * [tDBOutput_3 begin ] stop
 */



	
	/**
	 * [tMap_3 begin ] start
	 */

	

	
		
		ok_Hash.put("tMap_3", false);
		start_Hash.put("tMap_3", System.currentTimeMillis());
		
	
	currentComponent="tMap_3";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"row2");
					}
				
		int tos_count_tMap_3 = 0;
		




// ###############################
// # Lookup's keys initialization
// ###############################        

// ###############################
// # Vars initialization
class  Var__tMap_3__Struct  {
}
Var__tMap_3__Struct Var__tMap_3 = new Var__tMap_3__Struct();
// ###############################

// ###############################
// # Outputs initialization
rejet_dupStruct rejet_dup_tmp = new rejet_dupStruct();
// ###############################

        
        



        









 



/**
 * [tMap_3 begin ] stop
 */



	
	/**
	 * [tUniqRow_1 begin ] start
	 */

	

	
		
		ok_Hash.put("tUniqRow_1", false);
		start_Hash.put("tUniqRow_1", System.currentTimeMillis());
		
	
	currentComponent="tUniqRow_1";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"valide");
					}
				
		int tos_count_tUniqRow_1 = 0;
		

	
		class KeyStruct_tUniqRow_1 {
	
			private static final int DEFAULT_HASHCODE = 1;
		    private static final int PRIME = 31;
		    private int hashCode = DEFAULT_HASHCODE;
		    public boolean hashCodeDirty = true;
	
	        
					String nk;        
	        
		    @Override
			public int hashCode() {
				if (this.hashCodeDirty) {
					final int prime = PRIME;
					int result = DEFAULT_HASHCODE;
			
								result = prime * result + ((this.nk == null) ? 0 : this.nk.hashCode());
								
		    		this.hashCode = result;
		    		this.hashCodeDirty = false;		
				}
				return this.hashCode;
			}
			
			@Override
			public boolean equals(Object obj) {
				if (this == obj) return true;
				if (obj == null) return false;
				if (getClass() != obj.getClass()) return false;
				final KeyStruct_tUniqRow_1 other = (KeyStruct_tUniqRow_1) obj;
				
									if (this.nk == null) {
										if (other.nk != null) 
											return false;
								
									} else if (!this.nk.equals(other.nk))
								 
										return false;
								
				
				return true;
			}
	  
	        
		}

	
int nb_uniques_tUniqRow_1 = 0;
int nb_duplicates_tUniqRow_1 = 0;
KeyStruct_tUniqRow_1 finder_tUniqRow_1 = new KeyStruct_tUniqRow_1();
java.util.Set<KeyStruct_tUniqRow_1> keystUniqRow_1 = new java.util.HashSet<KeyStruct_tUniqRow_1>(); 

 



/**
 * [tUniqRow_1 begin ] stop
 */




	
	/**
	 * [tDBOutput_1 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBOutput_1", false);
		start_Hash.put("tDBOutput_1", System.currentTimeMillis());
		
	
	currentComponent="tDBOutput_1";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"rejet");
					}
				
		int tos_count_tDBOutput_1 = 0;
		





String dbschema_tDBOutput_1 = null;
	dbschema_tDBOutput_1 = "ops";
	

String tableName_tDBOutput_1 = null;
if(dbschema_tDBOutput_1 == null || dbschema_tDBOutput_1.trim().length() == 0) {
	tableName_tDBOutput_1 = ("rejet");
} else {
	tableName_tDBOutput_1 = dbschema_tDBOutput_1 + "\".\"" + ("rejet");
}


int nb_line_tDBOutput_1 = 0;
int nb_line_update_tDBOutput_1 = 0;
int nb_line_inserted_tDBOutput_1 = 0;
int nb_line_deleted_tDBOutput_1 = 0;
int nb_line_rejected_tDBOutput_1 = 0;

int deletedCount_tDBOutput_1=0;
int updatedCount_tDBOutput_1=0;
int insertedCount_tDBOutput_1=0;
int rowsToCommitCount_tDBOutput_1=0;
int rejectedCount_tDBOutput_1=0;

boolean whetherReject_tDBOutput_1 = false;

java.sql.Connection conn_tDBOutput_1 = null;
String dbUser_tDBOutput_1 = null;

	
    java.lang.Class.forName("org.postgresql.Driver");
    
        String url_tDBOutput_1 = "jdbc:postgresql://"+context.firewatch_pg_Server+":"+context.firewatch_pg_Port+"/"+context.firewatch_pg_Database;
    dbUser_tDBOutput_1 = context.firewatch_pg_Login;

	final String decryptedPassword_tDBOutput_1 = context.firewatch_pg_Password; 

    String dbPwd_tDBOutput_1 = decryptedPassword_tDBOutput_1;

    conn_tDBOutput_1 = java.sql.DriverManager.getConnection(url_tDBOutput_1,dbUser_tDBOutput_1,dbPwd_tDBOutput_1);
	
	resourceMap.put("conn_tDBOutput_1", conn_tDBOutput_1);
        conn_tDBOutput_1.setAutoCommit(false);
        int commitEvery_tDBOutput_1 = 10000;
        int commitCounter_tDBOutput_1 = 0;


   int batchSize_tDBOutput_1 = 10000;
   int batchSizeCounter_tDBOutput_1=0;

int count_tDBOutput_1=0;
	    String insert_tDBOutput_1 = "INSERT INTO \"" + tableName_tDBOutput_1 + "\" (\"lot_id\",\"job\",\"cible\",\"cause\",\"ligne_brute\") VALUES (?,?,?,?,?)";
	    
	    java.sql.PreparedStatement pstmt_tDBOutput_1 = conn_tDBOutput_1.prepareStatement(insert_tDBOutput_1);
	    resourceMap.put("pstmt_tDBOutput_1", pstmt_tDBOutput_1);
	    

 



/**
 * [tDBOutput_1 begin ] stop
 */



	
	/**
	 * [tMap_1 begin ] start
	 */

	

	
		
		ok_Hash.put("tMap_1", false);
		start_Hash.put("tMap_1", System.currentTimeMillis());
		
	
	currentComponent="tMap_1";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"row1");
					}
				
		int tos_count_tMap_1 = 0;
		




// ###############################
// # Lookup's keys initialization
// ###############################        

// ###############################
// # Vars initialization
class  Var__tMap_1__Struct  {
	String cause;
	String nk;
	Double lat;
	Double lon;
	Integer typeFinal;
	Boolean pays;
	Integer retenue;
}
Var__tMap_1__Struct Var__tMap_1 = new Var__tMap_1__Struct();
// ###############################

// ###############################
// # Outputs initialization
valideStruct valide_tmp = new valideStruct();
rejetStruct rejet_tmp = new rejetStruct();
// ###############################

        
        



        









 



/**
 * [tMap_1 begin ] stop
 */



	
	/**
	 * [tDBInput_1 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBInput_1", false);
		start_Hash.put("tDBInput_1", System.currentTimeMillis());
		
	
	currentComponent="tDBInput_1";

	
		int tos_count_tDBInput_1 = 0;
		
	
    
	
		    int nb_line_tDBInput_1 = 0;
		    java.sql.Connection conn_tDBInput_1 = null;
				String driverClass_tDBInput_1 = "org.postgresql.Driver";
			    java.lang.Class jdbcclazz_tDBInput_1 = java.lang.Class.forName(driverClass_tDBInput_1);
				String dbUser_tDBInput_1 = context.firewatch_pg_Login;
				
				
	final String decryptedPassword_tDBInput_1 = context.firewatch_pg_Password; 
				
				String dbPwd_tDBInput_1 = decryptedPassword_tDBInput_1;
				
				String url_tDBInput_1 = "jdbc:postgresql://" + context.firewatch_pg_Server + ":" + context.firewatch_pg_Port + "/" + context.firewatch_pg_Database + "?" + context.firewatch_pg_AdditionalParams;
				
				conn_tDBInput_1 = java.sql.DriverManager.getConnection(url_tDBInput_1,dbUser_tDBInput_1,dbPwd_tDBInput_1);
		        
				conn_tDBInput_1.setAutoCommit(false);
			
		    
			java.sql.Statement stmt_tDBInput_1 = conn_tDBInput_1.createStatement();

		    String dbquery_tDBInput_1 =  "SELECT id, lot_id, flux, fichier_source, latitude, longitude, bright_ti4, scan, track, acq_date, acq_time, satellite, i"
+"nstrument, confidence, version, bright_ti5, frp, daynight, type FROM stg.nasa_detection_brut ORDER BY CASE WHEN flux='AR"
+"CHIVE_SP' THEN 0 ELSE 1 END, id";
		    

            	globalMap.put("tDBInput_1_QUERY",dbquery_tDBInput_1);
		    java.sql.ResultSet rs_tDBInput_1 = null;

		    try {
		    	rs_tDBInput_1 = stmt_tDBInput_1.executeQuery(dbquery_tDBInput_1);
		    	java.sql.ResultSetMetaData rsmd_tDBInput_1 = rs_tDBInput_1.getMetaData();
		    	int colQtyInRs_tDBInput_1 = rsmd_tDBInput_1.getColumnCount();

		    String tmpContent_tDBInput_1 = null;
		    
		    
		    while (rs_tDBInput_1.next()) {
		        nb_line_tDBInput_1++;
		        
							if(colQtyInRs_tDBInput_1 < 1) {
								row1.id = null;
							} else {
		                          
            row1.id = rs_tDBInput_1.getLong(1);
            if(rs_tDBInput_1.wasNull()){
                    row1.id = null;
            }
		                    }
							if(colQtyInRs_tDBInput_1 < 2) {
								row1.lot_id = null;
							} else {
		                          
            row1.lot_id = rs_tDBInput_1.getLong(2);
            if(rs_tDBInput_1.wasNull()){
                    row1.lot_id = null;
            }
		                    }
							if(colQtyInRs_tDBInput_1 < 3) {
								row1.flux = null;
							} else {
	                         		
        	row1.flux = routines.system.JDBCUtil.getString(rs_tDBInput_1, 3, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 4) {
								row1.fichier_source = null;
							} else {
	                         		
        	row1.fichier_source = routines.system.JDBCUtil.getString(rs_tDBInput_1, 4, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 5) {
								row1.latitude = null;
							} else {
	                         		
        	row1.latitude = routines.system.JDBCUtil.getString(rs_tDBInput_1, 5, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 6) {
								row1.longitude = null;
							} else {
	                         		
        	row1.longitude = routines.system.JDBCUtil.getString(rs_tDBInput_1, 6, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 7) {
								row1.bright_ti4 = null;
							} else {
	                         		
        	row1.bright_ti4 = routines.system.JDBCUtil.getString(rs_tDBInput_1, 7, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 8) {
								row1.scan = null;
							} else {
	                         		
        	row1.scan = routines.system.JDBCUtil.getString(rs_tDBInput_1, 8, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 9) {
								row1.track = null;
							} else {
	                         		
        	row1.track = routines.system.JDBCUtil.getString(rs_tDBInput_1, 9, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 10) {
								row1.acq_date = null;
							} else {
	                         		
        	row1.acq_date = routines.system.JDBCUtil.getString(rs_tDBInput_1, 10, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 11) {
								row1.acq_time = null;
							} else {
	                         		
        	row1.acq_time = routines.system.JDBCUtil.getString(rs_tDBInput_1, 11, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 12) {
								row1.satellite = null;
							} else {
	                         		
        	row1.satellite = routines.system.JDBCUtil.getString(rs_tDBInput_1, 12, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 13) {
								row1.instrument = null;
							} else {
	                         		
        	row1.instrument = routines.system.JDBCUtil.getString(rs_tDBInput_1, 13, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 14) {
								row1.confidence = null;
							} else {
	                         		
        	row1.confidence = routines.system.JDBCUtil.getString(rs_tDBInput_1, 14, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 15) {
								row1.version = null;
							} else {
	                         		
        	row1.version = routines.system.JDBCUtil.getString(rs_tDBInput_1, 15, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 16) {
								row1.bright_ti5 = null;
							} else {
	                         		
        	row1.bright_ti5 = routines.system.JDBCUtil.getString(rs_tDBInput_1, 16, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 17) {
								row1.frp = null;
							} else {
	                         		
        	row1.frp = routines.system.JDBCUtil.getString(rs_tDBInput_1, 17, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 18) {
								row1.daynight = null;
							} else {
	                         		
        	row1.daynight = routines.system.JDBCUtil.getString(rs_tDBInput_1, 18, false);
		                    }
							if(colQtyInRs_tDBInput_1 < 19) {
								row1.type = null;
							} else {
	                         		
        	row1.type = routines.system.JDBCUtil.getString(rs_tDBInput_1, 19, false);
		                    }
					


 



/**
 * [tDBInput_1 begin ] stop
 */
	
	/**
	 * [tDBInput_1 main ] start
	 */

	

	
	
	currentComponent="tDBInput_1";

	

 


	tos_count_tDBInput_1++;

/**
 * [tDBInput_1 main ] stop
 */
	
	/**
	 * [tDBInput_1 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBInput_1";

	

 



/**
 * [tDBInput_1 process_data_begin ] stop
 */

	
	/**
	 * [tMap_1 main ] start
	 */

	

	
	
	currentComponent="tMap_1";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"row1"
						
						);
					}
					

		
		
		boolean hasCasePrimitiveKeyWithNull_tMap_1 = false;
		

        // ###############################
        // # Input tables (lookups)
		  boolean rejectedInnerJoin_tMap_1 = false;
		  boolean mainRowRejected_tMap_1 = false;
            				    								  
		// ###############################
        { // start of Var scope
        
	        // ###############################
        	// # Vars tables
        
Var__tMap_1__Struct Var = Var__tMap_1;
Var.cause = FireRoutines.validerDetection(row1.latitude, row1.longitude, row1.acq_date, row1.acq_time, row1.confidence, row1.bright_ti4, row1.frp, row1.daynight, row1.type);
Var.nk = Var.cause == null ? FireRoutines.cleNaturelle(row1.satellite, FireRoutines.dec(row1.latitude), FireRoutines.dec(row1.longitude), FireRoutines.horodatage(row1.acq_date, row1.acq_time)) : null;
Var.lat = Var.cause == null ? FireRoutines.dec(row1.latitude) : null;
Var.lon = Var.cause == null ? FireRoutines.dec(row1.longitude) : null;
Var.typeFinal = Var.cause == null ? FireRoutines.typeAvecR9(FireRoutines.typePoint(row1.type), Var.lat, Var.lon, row1.acq_date, Var.nk) : null;
Var.pays = Var.cause == null ? FireRoutines.dansPays(Var.lat, Var.lon, context.dossier_geo) : null;
Var.retenue = Var.cause == null ? FireRoutines.estRetenue(Var.typeFinal, Var.pays) : null;// ###############################
        // ###############################
        // # Output tables

valide = null;
rejet = null;


/* FW-PATCH filtre valide/rejet */
if (Var.cause == null) {
// # Output table : 'valide'
valide_tmp.nk = Var.nk;
valide_tmp.date_key = FireRoutines.dateKey(FireRoutines.horodatage(row1.acq_date, row1.acq_time));
valide_tmp.heure_key = FireRoutines.heureKey(FireRoutines.horodatage(row1.acq_date, row1.acq_time));
valide_tmp.zone_code = FireRoutines.zoneProche(FireRoutines.dec(row1.latitude), FireRoutines.dec(row1.longitude));
valide_tmp.satellite_code = row1.satellite.trim().toUpperCase();
valide_tmp.observation_utc = FireRoutines.horodatage(row1.acq_date, row1.acq_time);
valide_tmp.latitude = FireRoutines.dec(row1.latitude);
valide_tmp.longitude = FireRoutines.dec(row1.longitude);
valide_tmp.bright_ti4_k = FireRoutines.dec(row1.bright_ti4);
valide_tmp.bright_ti5_k = FireRoutines.dec(row1.bright_ti5);
valide_tmp.scan_km = FireRoutines.dec(row1.scan);
valide_tmp.track_km = FireRoutines.dec(row1.track);
valide_tmp.frp_mw = FireRoutines.dec(row1.frp);
valide_tmp.confiance_code = FireRoutines.confianceCode(row1.confidence);
valide_tmp.confiance_brute = row1.confidence;
valide_tmp.version_produit = row1.version;
valide_tmp.type_point = Var.typeFinal;
valide_tmp.jour_nuit = row1.daynight.trim().toUpperCase();
valide_tmp.lot_id = row1.lot_id;
valide_tmp.fichier_brut_uri = row1.fichier_source;
valide_tmp.type_infere = Integer.valueOf(9).equals(FireRoutines.typePoint(row1.type)) && Integer.valueOf(2).equals(Var.typeFinal);
valide_tmp.est_dans_pays = Var.pays;
valide_tmp.nombre_detection = 1;
valide_tmp.est_retenue = Var.retenue;
valide_tmp.frp_retenue_mw = FireRoutines.frpRetenue(Var.retenue, FireRoutines.dec(row1.frp));
valide_tmp.est_confiance_elevee = FireRoutines.bit("h".equals(FireRoutines.confianceCode(row1.confidence)));
valide_tmp.est_saturee = FireRoutines.estSaturee(FireRoutines.dec(row1.bright_ti4));
valide_tmp.est_nuit = FireRoutines.bit("N".equals(row1.daynight.trim().toUpperCase()));
valide_tmp.surface_pixel_km2 = FireRoutines.produit(FireRoutines.dec(row1.scan), FireRoutines.dec(row1.track));
valide_tmp.densite_frp_mw_km2 = FireRoutines.ratio(FireRoutines.dec(row1.frp), FireRoutines.produit(FireRoutines.dec(row1.scan), FireRoutines.dec(row1.track)));
valide_tmp.ecart_ti4_ti5_k = FireRoutines.difference(FireRoutines.dec(row1.bright_ti4), FireRoutines.dec(row1.bright_ti5));
valide = valide_tmp;
} else {
// # Output table : 'rejet' (cause renseignée)
rejet_tmp.lot_id = row1.lot_id;
rejet_tmp.job = "J2";
rejet_tmp.cible = "f_detection";
rejet_tmp.cause = Var.cause;
rejet_tmp.ligne_brute = String.join(";", row1.latitude, row1.longitude, row1.acq_date, row1.acq_time, row1.confidence, row1.bright_ti4, row1.frp, row1.daynight, row1.type);
rejet = rejet_tmp;
}
// ###### START REJECTS ##### 
// ###############################

} // end of Var scope

rejectedInnerJoin_tMap_1 = false;










 


	tos_count_tMap_1++;

/**
 * [tMap_1 main ] stop
 */
	
	/**
	 * [tMap_1 process_data_begin ] start
	 */

	

	
	
	currentComponent="tMap_1";

	

 



/**
 * [tMap_1 process_data_begin ] stop
 */
// Start of branch "valide"
if(valide != null) { 



	
	/**
	 * [tUniqRow_1 main ] start
	 */

	

	
	
	currentComponent="tUniqRow_1";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"valide"
						
						);
					}
					
row2 = null;			row3 = null;			
finder_tUniqRow_1.nk = valide.nk;	
finder_tUniqRow_1.hashCodeDirty = true;
if (!keystUniqRow_1.contains(finder_tUniqRow_1)) {
		KeyStruct_tUniqRow_1 new_tUniqRow_1 = new KeyStruct_tUniqRow_1();

		
new_tUniqRow_1.nk = valide.nk;
		
		keystUniqRow_1.add(new_tUniqRow_1);if(row3 == null){ 
	
	row3 = new row3Struct();
}row3.nk = valide.nk;			row3.date_key = valide.date_key;			row3.heure_key = valide.heure_key;			row3.zone_code = valide.zone_code;			row3.satellite_code = valide.satellite_code;			row3.observation_utc = valide.observation_utc;			row3.latitude = valide.latitude;			row3.longitude = valide.longitude;			row3.bright_ti4_k = valide.bright_ti4_k;			row3.bright_ti5_k = valide.bright_ti5_k;			row3.scan_km = valide.scan_km;			row3.track_km = valide.track_km;			row3.frp_mw = valide.frp_mw;			row3.confiance_code = valide.confiance_code;			row3.confiance_brute = valide.confiance_brute;			row3.version_produit = valide.version_produit;			row3.type_point = valide.type_point;			row3.jour_nuit = valide.jour_nuit;			row3.lot_id = valide.lot_id;			row3.fichier_brut_uri = valide.fichier_brut_uri;			row3.type_infere = valide.type_infere;			row3.est_dans_pays = valide.est_dans_pays;			row3.nombre_detection = valide.nombre_detection;			row3.est_retenue = valide.est_retenue;			row3.frp_retenue_mw = valide.frp_retenue_mw;			row3.est_confiance_elevee = valide.est_confiance_elevee;			row3.est_saturee = valide.est_saturee;			row3.est_nuit = valide.est_nuit;			row3.surface_pixel_km2 = valide.surface_pixel_km2;			row3.densite_frp_mw_km2 = valide.densite_frp_mw_km2;			row3.ecart_ti4_ti5_k = valide.ecart_ti4_ti5_k;					
		nb_uniques_tUniqRow_1++;
	} else {
if(row2 == null){ 
	
	row2 = new row2Struct();
}				row2.nk = valide.nk;			row2.date_key = valide.date_key;			row2.heure_key = valide.heure_key;			row2.zone_code = valide.zone_code;			row2.satellite_code = valide.satellite_code;			row2.observation_utc = valide.observation_utc;			row2.latitude = valide.latitude;			row2.longitude = valide.longitude;			row2.bright_ti4_k = valide.bright_ti4_k;			row2.bright_ti5_k = valide.bright_ti5_k;			row2.scan_km = valide.scan_km;			row2.track_km = valide.track_km;			row2.frp_mw = valide.frp_mw;			row2.confiance_code = valide.confiance_code;			row2.confiance_brute = valide.confiance_brute;			row2.version_produit = valide.version_produit;			row2.type_point = valide.type_point;			row2.jour_nuit = valide.jour_nuit;			row2.lot_id = valide.lot_id;			row2.fichier_brut_uri = valide.fichier_brut_uri;			row2.type_infere = valide.type_infere;			row2.est_dans_pays = valide.est_dans_pays;			row2.nombre_detection = valide.nombre_detection;			row2.est_retenue = valide.est_retenue;			row2.frp_retenue_mw = valide.frp_retenue_mw;			row2.est_confiance_elevee = valide.est_confiance_elevee;			row2.est_saturee = valide.est_saturee;			row2.est_nuit = valide.est_nuit;			row2.surface_pixel_km2 = valide.surface_pixel_km2;			row2.densite_frp_mw_km2 = valide.densite_frp_mw_km2;			row2.ecart_ti4_ti5_k = valide.ecart_ti4_ti5_k;			
	  nb_duplicates_tUniqRow_1++;
	}

 


	tos_count_tUniqRow_1++;

/**
 * [tUniqRow_1 main ] stop
 */
	
	/**
	 * [tUniqRow_1 process_data_begin ] start
	 */

	

	
	
	currentComponent="tUniqRow_1";

	

 



/**
 * [tUniqRow_1 process_data_begin ] stop
 */
// Start of branch "row3"
if(row3 != null) { 



	
	/**
	 * [tMap_2 main ] start
	 */

	

	
	
	currentComponent="tMap_2";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"row3"
						
						);
					}
					

		
		
		boolean hasCasePrimitiveKeyWithNull_tMap_2 = false;
		

        // ###############################
        // # Input tables (lookups)
		  boolean rejectedInnerJoin_tMap_2 = false;
		  boolean mainRowRejected_tMap_2 = false;
            				    								  
		

				///////////////////////////////////////////////
				// Starting Lookup Table "row4" 
				///////////////////////////////////////////////


				
				
                            
 					    boolean forceLooprow4 = false;
       		  	    	
       		  	    	
 							row4Struct row4ObjectFromLookup = null;
                          
		           		  	if(!rejectedInnerJoin_tMap_2) { // G_TM_M_020

								
								hasCasePrimitiveKeyWithNull_tMap_2 = false;
								
                        		    		    row4HashKey.zone_code = row3.zone_code;
                        		    		

								
		                        	row4HashKey.hashCodeDirty = true;
                        		
	  					
	  							
			  					
			  					
	  					
		  							tHash_Lookup_row4.lookup( row4HashKey );

	  							

	  							

 								
								  
								  if(!tHash_Lookup_row4.hasNext()) { // G_TM_M_090

  								
		  				
	  								
			  							rejectedInnerJoin_tMap_2 = true;
	  								
						
									
  									  		
 								
								  
								  } // G_TM_M_090

  								



							} // G_TM_M_020
			           		  	  
							
				           		if(tHash_Lookup_row4 != null && tHash_Lookup_row4.getCount(row4HashKey) > 1) { // G 071
			  							
			  						
									 		
									//System.out.println("WARNING: UNIQUE MATCH is configured for the lookup 'row4' and it contains more one result from keys :  row4.zone_code = '" + row4HashKey.zone_code + "'");
								} // G 071
							

							row4Struct row4 = null;
                    		  	 
							   
                    		  	 
	       		  	    	row4Struct fromLookup_row4 = null;
							row4 = row4Default;
										 
							
								 
							
							
								if (tHash_Lookup_row4 !=null && tHash_Lookup_row4.hasNext()) { // G 099
								
							
								
								fromLookup_row4 = tHash_Lookup_row4.next();

							
							
								} // G 099
							
							

							if(fromLookup_row4 != null) {
								row4 = fromLookup_row4;
							}
							
							
							
			  							
								
	                    		  	
		                    
	            	
	           	
	            	
	            	
	            

				///////////////////////////////////////////////
				// Starting Lookup Table "row5" 
				///////////////////////////////////////////////


				
				
                            
 					    boolean forceLooprow5 = false;
       		  	    	
       		  	    	
 							row5Struct row5ObjectFromLookup = null;
                          
		           		  	if(!rejectedInnerJoin_tMap_2) { // G_TM_M_020

								
								hasCasePrimitiveKeyWithNull_tMap_2 = false;
								
                        		    		    row5HashKey.satellite_code = row3.satellite_code;
                        		    		

								
		                        	row5HashKey.hashCodeDirty = true;
                        		
	  					
	  							
			  					
			  					
	  					
		  							tHash_Lookup_row5.lookup( row5HashKey );

	  							

	  							

 								
								  
								  if(!tHash_Lookup_row5.hasNext()) { // G_TM_M_090

  								
		  				
	  								
			  							rejectedInnerJoin_tMap_2 = true;
	  								
						
									
  									  		
 								
								  
								  } // G_TM_M_090

  								



							} // G_TM_M_020
			           		  	  
							
				           		if(tHash_Lookup_row5 != null && tHash_Lookup_row5.getCount(row5HashKey) > 1) { // G 071
			  							
			  						
									 		
									//System.out.println("WARNING: UNIQUE MATCH is configured for the lookup 'row5' and it contains more one result from keys :  row5.satellite_code = '" + row5HashKey.satellite_code + "'");
								} // G 071
							

							row5Struct row5 = null;
                    		  	 
							   
                    		  	 
	       		  	    	row5Struct fromLookup_row5 = null;
							row5 = row5Default;
										 
							
								 
							
							
								if (tHash_Lookup_row5 !=null && tHash_Lookup_row5.hasNext()) { // G 099
								
							
								
								fromLookup_row5 = tHash_Lookup_row5.next();

							
							
								} // G 099
							
							

							if(fromLookup_row5 != null) {
								row5 = fromLookup_row5;
							}
							
							
							
			  							
								
	                    		  	
		                    
	            	
	            	
	            // ###############################
        { // start of Var scope
        
	        // ###############################
        	// # Vars tables
        
Var__tMap_2__Struct Var = Var__tMap_2;// ###############################
        // ###############################
        // # Output tables

faits = null;
rejet_cle = null;

if(!rejectedInnerJoin_tMap_2 ) {

// # Output table : 'faits'
faits_tmp.detection_nk = row3.nk;
faits_tmp.date_key = row3.date_key;
faits_tmp.heure_key = row3.heure_key;
faits_tmp.zone_key = row4.zone_key;
faits_tmp.satellite_key = row5.satellite_key;
faits_tmp.observation_utc = row3.observation_utc;
faits_tmp.latitude = row3.latitude;
faits_tmp.longitude = row3.longitude;
faits_tmp.bright_ti4_k = row3.bright_ti4_k;
faits_tmp.bright_ti5_k = row3.bright_ti5_k;
faits_tmp.scan_km = row3.scan_km;
faits_tmp.track_km = row3.track_km;
faits_tmp.frp_mw = row3.frp_mw;
faits_tmp.confiance_code = row3.confiance_code;
faits_tmp.confiance_brute = row3.confiance_brute;
faits_tmp.version_produit = row3.version_produit;
faits_tmp.type_point = row3.type_point;
faits_tmp.jour_nuit = row3.jour_nuit;
faits_tmp.lot_id = row3.lot_id;
faits_tmp.fichier_brut_uri = row3.fichier_brut_uri;
faits_tmp.type_infere = row3.type_infere;
faits_tmp.est_dans_pays = row3.est_dans_pays;
faits_tmp.nombre_detection = row3.nombre_detection;
faits_tmp.est_retenue = row3.est_retenue;
faits_tmp.frp_retenue_mw = row3.frp_retenue_mw;
faits_tmp.est_confiance_elevee = row3.est_confiance_elevee;
faits_tmp.est_saturee = row3.est_saturee;
faits_tmp.est_nuit = row3.est_nuit;
faits_tmp.surface_pixel_km2 = row3.surface_pixel_km2;
faits_tmp.densite_frp_mw_km2 = row3.densite_frp_mw_km2;
faits_tmp.ecart_ti4_ti5_k = row3.ecart_ti4_ti5_k;
faits = faits_tmp;
} // closing inner join bracket (1)
// ###### START REJECTS ##### 

// # Output reject table : 'rejet_cle'
// # Filter conditions 
if( rejectedInnerJoin_tMap_2 ) {
rejet_cle_tmp.lot_id = row3.lot_id;
rejet_cle_tmp.job = "J2";
rejet_cle_tmp.cible = "f_detection";
rejet_cle_tmp.cause = "zone ou satellite inconnu";
rejet_cle_tmp.ligne_brute = row3.nk;
rejet_cle = rejet_cle_tmp;
} // closing filter/reject
// ###############################

} // end of Var scope

rejectedInnerJoin_tMap_2 = false;










 


	tos_count_tMap_2++;

/**
 * [tMap_2 main ] stop
 */
	
	/**
	 * [tMap_2 process_data_begin ] start
	 */

	

	
	
	currentComponent="tMap_2";

	

 



/**
 * [tMap_2 process_data_begin ] stop
 */
// Start of branch "faits"
if(faits != null) { 



	
	/**
	 * [tDBOutput_2 main ] start
	 */

	

	
	
	currentComponent="tDBOutput_2";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"faits"
						
						);
					}
					



        whetherReject_tDBOutput_2 = false;
                    if(faits.detection_nk == null) {
pstmt_tDBOutput_2.setNull(1, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_2.setString(1, faits.detection_nk);
}

                    if(faits.date_key == null) {
pstmt_tDBOutput_2.setNull(2, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(2, faits.date_key);
}

                    if(faits.heure_key == null) {
pstmt_tDBOutput_2.setNull(3, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(3, faits.heure_key);
}

                    if(faits.zone_key == null) {
pstmt_tDBOutput_2.setNull(4, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(4, faits.zone_key);
}

                    if(faits.satellite_key == null) {
pstmt_tDBOutput_2.setNull(5, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(5, faits.satellite_key);
}

                    if(faits.observation_utc != null) {
pstmt_tDBOutput_2.setTimestamp(6, new java.sql.Timestamp(faits.observation_utc.getTime()));
} else {
pstmt_tDBOutput_2.setNull(6, java.sql.Types.TIMESTAMP);
}

                    if(faits.latitude == null) {
pstmt_tDBOutput_2.setNull(7, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(7, faits.latitude);
}

                    if(faits.longitude == null) {
pstmt_tDBOutput_2.setNull(8, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(8, faits.longitude);
}

                    if(faits.bright_ti4_k == null) {
pstmt_tDBOutput_2.setNull(9, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(9, faits.bright_ti4_k);
}

                    if(faits.bright_ti5_k == null) {
pstmt_tDBOutput_2.setNull(10, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(10, faits.bright_ti5_k);
}

                    if(faits.scan_km == null) {
pstmt_tDBOutput_2.setNull(11, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(11, faits.scan_km);
}

                    if(faits.track_km == null) {
pstmt_tDBOutput_2.setNull(12, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(12, faits.track_km);
}

                    if(faits.frp_mw == null) {
pstmt_tDBOutput_2.setNull(13, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(13, faits.frp_mw);
}

                    if(faits.confiance_code == null) {
pstmt_tDBOutput_2.setNull(14, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_2.setString(14, faits.confiance_code);
}

                    if(faits.confiance_brute == null) {
pstmt_tDBOutput_2.setNull(15, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_2.setString(15, faits.confiance_brute);
}

                    if(faits.version_produit == null) {
pstmt_tDBOutput_2.setNull(16, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_2.setString(16, faits.version_produit);
}

                    if(faits.type_point == null) {
pstmt_tDBOutput_2.setNull(17, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(17, faits.type_point);
}

                    if(faits.jour_nuit == null) {
pstmt_tDBOutput_2.setNull(18, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_2.setString(18, faits.jour_nuit);
}

                    if(faits.lot_id == null) {
pstmt_tDBOutput_2.setNull(19, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setLong(19, faits.lot_id);
}

                    if(faits.fichier_brut_uri == null) {
pstmt_tDBOutput_2.setNull(20, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_2.setString(20, faits.fichier_brut_uri);
}

                    if(faits.type_infere == null) {
pstmt_tDBOutput_2.setNull(21, java.sql.Types.BOOLEAN);
} else {pstmt_tDBOutput_2.setBoolean(21, faits.type_infere);
}

                    if(faits.est_dans_pays == null) {
pstmt_tDBOutput_2.setNull(22, java.sql.Types.BOOLEAN);
} else {pstmt_tDBOutput_2.setBoolean(22, faits.est_dans_pays);
}

                    if(faits.nombre_detection == null) {
pstmt_tDBOutput_2.setNull(23, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(23, faits.nombre_detection);
}

                    if(faits.est_retenue == null) {
pstmt_tDBOutput_2.setNull(24, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(24, faits.est_retenue);
}

                    if(faits.frp_retenue_mw == null) {
pstmt_tDBOutput_2.setNull(25, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(25, faits.frp_retenue_mw);
}

                    if(faits.est_confiance_elevee == null) {
pstmt_tDBOutput_2.setNull(26, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(26, faits.est_confiance_elevee);
}

                    if(faits.est_saturee == null) {
pstmt_tDBOutput_2.setNull(27, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(27, faits.est_saturee);
}

                    if(faits.est_nuit == null) {
pstmt_tDBOutput_2.setNull(28, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_2.setInt(28, faits.est_nuit);
}

                    if(faits.surface_pixel_km2 == null) {
pstmt_tDBOutput_2.setNull(29, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(29, faits.surface_pixel_km2);
}

                    if(faits.densite_frp_mw_km2 == null) {
pstmt_tDBOutput_2.setNull(30, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(30, faits.densite_frp_mw_km2);
}

                    if(faits.ecart_ti4_ti5_k == null) {
pstmt_tDBOutput_2.setNull(31, java.sql.Types.DOUBLE);
} else {pstmt_tDBOutput_2.setDouble(31, faits.ecart_ti4_ti5_k);
}

			
    		pstmt_tDBOutput_2.addBatch();
    		nb_line_tDBOutput_2++;
    		  
    		  
    		  batchSizeCounter_tDBOutput_2++;
    		  
    			if ((batchSize_tDBOutput_2 > 0) && (batchSize_tDBOutput_2 <= batchSizeCounter_tDBOutput_2)) {
                try {
						int countSum_tDBOutput_2 = 0;
						    
						for(int countEach_tDBOutput_2: pstmt_tDBOutput_2.executeBatch()) {
							countSum_tDBOutput_2 += (countEach_tDBOutput_2 < 0 ? 0 : countEach_tDBOutput_2);
						}
				    	rowsToCommitCount_tDBOutput_2 += countSum_tDBOutput_2;
				    	
				    		insertedCount_tDBOutput_2 += countSum_tDBOutput_2;
				    	
            	    	batchSizeCounter_tDBOutput_2 = 0;
                }catch (java.sql.BatchUpdateException e_tDBOutput_2){
globalMap.put("tDBOutput_2_ERROR_MESSAGE",e_tDBOutput_2.getMessage());
				    	java.sql.SQLException ne_tDBOutput_2 = e_tDBOutput_2.getNextException(),sqle_tDBOutput_2=null;
				    	String errormessage_tDBOutput_2;
						if (ne_tDBOutput_2 != null) {
							// build new exception to provide the original cause
							sqle_tDBOutput_2 = new java.sql.SQLException(e_tDBOutput_2.getMessage() + "\ncaused by: " + ne_tDBOutput_2.getMessage(), ne_tDBOutput_2.getSQLState(), ne_tDBOutput_2.getErrorCode(), ne_tDBOutput_2);
							errormessage_tDBOutput_2 = sqle_tDBOutput_2.getMessage();
						}else{
							errormessage_tDBOutput_2 = e_tDBOutput_2.getMessage();
						}
				    	
				    	int countSum_tDBOutput_2 = 0;
						for(int countEach_tDBOutput_2: e_tDBOutput_2.getUpdateCounts()) {
							countSum_tDBOutput_2 += (countEach_tDBOutput_2 < 0 ? 0 : countEach_tDBOutput_2);
						}
						rowsToCommitCount_tDBOutput_2 += countSum_tDBOutput_2;
						
				    		insertedCount_tDBOutput_2 += countSum_tDBOutput_2;
				    	
				    	System.err.println(errormessage_tDBOutput_2);
				    	
					}
    			}
    		
    		    commitCounter_tDBOutput_2++;
                if(commitEvery_tDBOutput_2 <= commitCounter_tDBOutput_2) {
                if ((batchSize_tDBOutput_2 > 0) && (batchSizeCounter_tDBOutput_2 > 0)) {
                try {
                		int countSum_tDBOutput_2 = 0;
                		    
						for(int countEach_tDBOutput_2: pstmt_tDBOutput_2.executeBatch()) {
							countSum_tDBOutput_2 += (countEach_tDBOutput_2 < 0 ? 0 : countEach_tDBOutput_2);
						}
            	    	rowsToCommitCount_tDBOutput_2 += countSum_tDBOutput_2;
            	    	
            	    		insertedCount_tDBOutput_2 += countSum_tDBOutput_2;
            	    	
                batchSizeCounter_tDBOutput_2 = 0;
               }catch (java.sql.BatchUpdateException e_tDBOutput_2){
globalMap.put("tDBOutput_2_ERROR_MESSAGE",e_tDBOutput_2.getMessage());
			    	java.sql.SQLException ne_tDBOutput_2 = e_tDBOutput_2.getNextException(),sqle_tDBOutput_2=null;
			    	String errormessage_tDBOutput_2;
					if (ne_tDBOutput_2 != null) {
						// build new exception to provide the original cause
						sqle_tDBOutput_2 = new java.sql.SQLException(e_tDBOutput_2.getMessage() + "\ncaused by: " + ne_tDBOutput_2.getMessage(), ne_tDBOutput_2.getSQLState(), ne_tDBOutput_2.getErrorCode(), ne_tDBOutput_2);
						errormessage_tDBOutput_2 = sqle_tDBOutput_2.getMessage();
					}else{
						errormessage_tDBOutput_2 = e_tDBOutput_2.getMessage();
					}
			    	
			    	int countSum_tDBOutput_2 = 0;
					for(int countEach_tDBOutput_2: e_tDBOutput_2.getUpdateCounts()) {
						countSum_tDBOutput_2 += (countEach_tDBOutput_2 < 0 ? 0 : countEach_tDBOutput_2);
					}
					rowsToCommitCount_tDBOutput_2 += countSum_tDBOutput_2;
					
			    		insertedCount_tDBOutput_2 += countSum_tDBOutput_2;
			    	
			    	System.err.println(errormessage_tDBOutput_2);
			    	
				}
            }
                    if(rowsToCommitCount_tDBOutput_2 != 0){
                    	
                    }
                    conn_tDBOutput_2.commit();
                    if(rowsToCommitCount_tDBOutput_2 != 0){
                    	
                    	rowsToCommitCount_tDBOutput_2 = 0;
                    }
                    commitCounter_tDBOutput_2=0;
                }

 


	tos_count_tDBOutput_2++;

/**
 * [tDBOutput_2 main ] stop
 */
	
	/**
	 * [tDBOutput_2 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBOutput_2";

	

 



/**
 * [tDBOutput_2 process_data_begin ] stop
 */
	
	/**
	 * [tDBOutput_2 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBOutput_2";

	

 



/**
 * [tDBOutput_2 process_data_end ] stop
 */

} // End of branch "faits"




// Start of branch "rejet_cle"
if(rejet_cle != null) { 



	
	/**
	 * [tDBOutput_4 main ] start
	 */

	

	
	
	currentComponent="tDBOutput_4";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"rejet_cle"
						
						);
					}
					



        whetherReject_tDBOutput_4 = false;
                    if(rejet_cle.lot_id == null) {
pstmt_tDBOutput_4.setNull(1, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_4.setLong(1, rejet_cle.lot_id);
}

                    if(rejet_cle.job == null) {
pstmt_tDBOutput_4.setNull(2, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_4.setString(2, rejet_cle.job);
}

                    if(rejet_cle.cible == null) {
pstmt_tDBOutput_4.setNull(3, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_4.setString(3, rejet_cle.cible);
}

                    if(rejet_cle.cause == null) {
pstmt_tDBOutput_4.setNull(4, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_4.setString(4, rejet_cle.cause);
}

                    if(rejet_cle.ligne_brute == null) {
pstmt_tDBOutput_4.setNull(5, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_4.setString(5, rejet_cle.ligne_brute);
}

			
    		pstmt_tDBOutput_4.addBatch();
    		nb_line_tDBOutput_4++;
    		  
    		  
    		  batchSizeCounter_tDBOutput_4++;
    		  
    			if ((batchSize_tDBOutput_4 > 0) && (batchSize_tDBOutput_4 <= batchSizeCounter_tDBOutput_4)) {
                try {
						int countSum_tDBOutput_4 = 0;
						    
						for(int countEach_tDBOutput_4: pstmt_tDBOutput_4.executeBatch()) {
							countSum_tDBOutput_4 += (countEach_tDBOutput_4 < 0 ? 0 : countEach_tDBOutput_4);
						}
				    	rowsToCommitCount_tDBOutput_4 += countSum_tDBOutput_4;
				    	
				    		insertedCount_tDBOutput_4 += countSum_tDBOutput_4;
				    	
            	    	batchSizeCounter_tDBOutput_4 = 0;
                }catch (java.sql.BatchUpdateException e_tDBOutput_4){
globalMap.put("tDBOutput_4_ERROR_MESSAGE",e_tDBOutput_4.getMessage());
				    	java.sql.SQLException ne_tDBOutput_4 = e_tDBOutput_4.getNextException(),sqle_tDBOutput_4=null;
				    	String errormessage_tDBOutput_4;
						if (ne_tDBOutput_4 != null) {
							// build new exception to provide the original cause
							sqle_tDBOutput_4 = new java.sql.SQLException(e_tDBOutput_4.getMessage() + "\ncaused by: " + ne_tDBOutput_4.getMessage(), ne_tDBOutput_4.getSQLState(), ne_tDBOutput_4.getErrorCode(), ne_tDBOutput_4);
							errormessage_tDBOutput_4 = sqle_tDBOutput_4.getMessage();
						}else{
							errormessage_tDBOutput_4 = e_tDBOutput_4.getMessage();
						}
				    	
				    	int countSum_tDBOutput_4 = 0;
						for(int countEach_tDBOutput_4: e_tDBOutput_4.getUpdateCounts()) {
							countSum_tDBOutput_4 += (countEach_tDBOutput_4 < 0 ? 0 : countEach_tDBOutput_4);
						}
						rowsToCommitCount_tDBOutput_4 += countSum_tDBOutput_4;
						
				    		insertedCount_tDBOutput_4 += countSum_tDBOutput_4;
				    	
				    	System.err.println(errormessage_tDBOutput_4);
				    	
					}
    			}
    		
    		    commitCounter_tDBOutput_4++;
                if(commitEvery_tDBOutput_4 <= commitCounter_tDBOutput_4) {
                if ((batchSize_tDBOutput_4 > 0) && (batchSizeCounter_tDBOutput_4 > 0)) {
                try {
                		int countSum_tDBOutput_4 = 0;
                		    
						for(int countEach_tDBOutput_4: pstmt_tDBOutput_4.executeBatch()) {
							countSum_tDBOutput_4 += (countEach_tDBOutput_4 < 0 ? 0 : countEach_tDBOutput_4);
						}
            	    	rowsToCommitCount_tDBOutput_4 += countSum_tDBOutput_4;
            	    	
            	    		insertedCount_tDBOutput_4 += countSum_tDBOutput_4;
            	    	
                batchSizeCounter_tDBOutput_4 = 0;
               }catch (java.sql.BatchUpdateException e_tDBOutput_4){
globalMap.put("tDBOutput_4_ERROR_MESSAGE",e_tDBOutput_4.getMessage());
			    	java.sql.SQLException ne_tDBOutput_4 = e_tDBOutput_4.getNextException(),sqle_tDBOutput_4=null;
			    	String errormessage_tDBOutput_4;
					if (ne_tDBOutput_4 != null) {
						// build new exception to provide the original cause
						sqle_tDBOutput_4 = new java.sql.SQLException(e_tDBOutput_4.getMessage() + "\ncaused by: " + ne_tDBOutput_4.getMessage(), ne_tDBOutput_4.getSQLState(), ne_tDBOutput_4.getErrorCode(), ne_tDBOutput_4);
						errormessage_tDBOutput_4 = sqle_tDBOutput_4.getMessage();
					}else{
						errormessage_tDBOutput_4 = e_tDBOutput_4.getMessage();
					}
			    	
			    	int countSum_tDBOutput_4 = 0;
					for(int countEach_tDBOutput_4: e_tDBOutput_4.getUpdateCounts()) {
						countSum_tDBOutput_4 += (countEach_tDBOutput_4 < 0 ? 0 : countEach_tDBOutput_4);
					}
					rowsToCommitCount_tDBOutput_4 += countSum_tDBOutput_4;
					
			    		insertedCount_tDBOutput_4 += countSum_tDBOutput_4;
			    	
			    	System.err.println(errormessage_tDBOutput_4);
			    	
				}
            }
                    if(rowsToCommitCount_tDBOutput_4 != 0){
                    	
                    }
                    conn_tDBOutput_4.commit();
                    if(rowsToCommitCount_tDBOutput_4 != 0){
                    	
                    	rowsToCommitCount_tDBOutput_4 = 0;
                    }
                    commitCounter_tDBOutput_4=0;
                }

 


	tos_count_tDBOutput_4++;

/**
 * [tDBOutput_4 main ] stop
 */
	
	/**
	 * [tDBOutput_4 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBOutput_4";

	

 



/**
 * [tDBOutput_4 process_data_begin ] stop
 */
	
	/**
	 * [tDBOutput_4 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBOutput_4";

	

 



/**
 * [tDBOutput_4 process_data_end ] stop
 */

} // End of branch "rejet_cle"




	
	/**
	 * [tMap_2 process_data_end ] start
	 */

	

	
	
	currentComponent="tMap_2";

	

 



/**
 * [tMap_2 process_data_end ] stop
 */

} // End of branch "row3"




// Start of branch "row2"
if(row2 != null) { 



	
	/**
	 * [tMap_3 main ] start
	 */

	

	
	
	currentComponent="tMap_3";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"row2"
						
						);
					}
					

		
		
		boolean hasCasePrimitiveKeyWithNull_tMap_3 = false;
		

        // ###############################
        // # Input tables (lookups)
		  boolean rejectedInnerJoin_tMap_3 = false;
		  boolean mainRowRejected_tMap_3 = false;
            				    								  
		// ###############################
        { // start of Var scope
        
	        // ###############################
        	// # Vars tables
        
Var__tMap_3__Struct Var = Var__tMap_3;// ###############################
        // ###############################
        // # Output tables

rejet_dup = null;


// # Output table : 'rejet_dup'
rejet_dup_tmp.lot_id = row2.lot_id;
rejet_dup_tmp.job = "J2";
rejet_dup_tmp.cible = "f_detection";
rejet_dup_tmp.cause = "doublon";
rejet_dup_tmp.ligne_brute = row2.nk;
rejet_dup = rejet_dup_tmp;
// ###############################

} // end of Var scope

rejectedInnerJoin_tMap_3 = false;










 


	tos_count_tMap_3++;

/**
 * [tMap_3 main ] stop
 */
	
	/**
	 * [tMap_3 process_data_begin ] start
	 */

	

	
	
	currentComponent="tMap_3";

	

 



/**
 * [tMap_3 process_data_begin ] stop
 */
// Start of branch "rejet_dup"
if(rejet_dup != null) { 



	
	/**
	 * [tDBOutput_3 main ] start
	 */

	

	
	
	currentComponent="tDBOutput_3";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"rejet_dup"
						
						);
					}
					



        whetherReject_tDBOutput_3 = false;
                    if(rejet_dup.lot_id == null) {
pstmt_tDBOutput_3.setNull(1, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_3.setLong(1, rejet_dup.lot_id);
}

                    if(rejet_dup.job == null) {
pstmt_tDBOutput_3.setNull(2, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_3.setString(2, rejet_dup.job);
}

                    if(rejet_dup.cible == null) {
pstmt_tDBOutput_3.setNull(3, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_3.setString(3, rejet_dup.cible);
}

                    if(rejet_dup.cause == null) {
pstmt_tDBOutput_3.setNull(4, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_3.setString(4, rejet_dup.cause);
}

                    if(rejet_dup.ligne_brute == null) {
pstmt_tDBOutput_3.setNull(5, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_3.setString(5, rejet_dup.ligne_brute);
}

			
    		pstmt_tDBOutput_3.addBatch();
    		nb_line_tDBOutput_3++;
    		  
    		  
    		  batchSizeCounter_tDBOutput_3++;
    		  
    			if ((batchSize_tDBOutput_3 > 0) && (batchSize_tDBOutput_3 <= batchSizeCounter_tDBOutput_3)) {
                try {
						int countSum_tDBOutput_3 = 0;
						    
						for(int countEach_tDBOutput_3: pstmt_tDBOutput_3.executeBatch()) {
							countSum_tDBOutput_3 += (countEach_tDBOutput_3 < 0 ? 0 : countEach_tDBOutput_3);
						}
				    	rowsToCommitCount_tDBOutput_3 += countSum_tDBOutput_3;
				    	
				    		insertedCount_tDBOutput_3 += countSum_tDBOutput_3;
				    	
            	    	batchSizeCounter_tDBOutput_3 = 0;
                }catch (java.sql.BatchUpdateException e_tDBOutput_3){
globalMap.put("tDBOutput_3_ERROR_MESSAGE",e_tDBOutput_3.getMessage());
				    	java.sql.SQLException ne_tDBOutput_3 = e_tDBOutput_3.getNextException(),sqle_tDBOutput_3=null;
				    	String errormessage_tDBOutput_3;
						if (ne_tDBOutput_3 != null) {
							// build new exception to provide the original cause
							sqle_tDBOutput_3 = new java.sql.SQLException(e_tDBOutput_3.getMessage() + "\ncaused by: " + ne_tDBOutput_3.getMessage(), ne_tDBOutput_3.getSQLState(), ne_tDBOutput_3.getErrorCode(), ne_tDBOutput_3);
							errormessage_tDBOutput_3 = sqle_tDBOutput_3.getMessage();
						}else{
							errormessage_tDBOutput_3 = e_tDBOutput_3.getMessage();
						}
				    	
				    	int countSum_tDBOutput_3 = 0;
						for(int countEach_tDBOutput_3: e_tDBOutput_3.getUpdateCounts()) {
							countSum_tDBOutput_3 += (countEach_tDBOutput_3 < 0 ? 0 : countEach_tDBOutput_3);
						}
						rowsToCommitCount_tDBOutput_3 += countSum_tDBOutput_3;
						
				    		insertedCount_tDBOutput_3 += countSum_tDBOutput_3;
				    	
				    	System.err.println(errormessage_tDBOutput_3);
				    	
					}
    			}
    		
    		    commitCounter_tDBOutput_3++;
                if(commitEvery_tDBOutput_3 <= commitCounter_tDBOutput_3) {
                if ((batchSize_tDBOutput_3 > 0) && (batchSizeCounter_tDBOutput_3 > 0)) {
                try {
                		int countSum_tDBOutput_3 = 0;
                		    
						for(int countEach_tDBOutput_3: pstmt_tDBOutput_3.executeBatch()) {
							countSum_tDBOutput_3 += (countEach_tDBOutput_3 < 0 ? 0 : countEach_tDBOutput_3);
						}
            	    	rowsToCommitCount_tDBOutput_3 += countSum_tDBOutput_3;
            	    	
            	    		insertedCount_tDBOutput_3 += countSum_tDBOutput_3;
            	    	
                batchSizeCounter_tDBOutput_3 = 0;
               }catch (java.sql.BatchUpdateException e_tDBOutput_3){
globalMap.put("tDBOutput_3_ERROR_MESSAGE",e_tDBOutput_3.getMessage());
			    	java.sql.SQLException ne_tDBOutput_3 = e_tDBOutput_3.getNextException(),sqle_tDBOutput_3=null;
			    	String errormessage_tDBOutput_3;
					if (ne_tDBOutput_3 != null) {
						// build new exception to provide the original cause
						sqle_tDBOutput_3 = new java.sql.SQLException(e_tDBOutput_3.getMessage() + "\ncaused by: " + ne_tDBOutput_3.getMessage(), ne_tDBOutput_3.getSQLState(), ne_tDBOutput_3.getErrorCode(), ne_tDBOutput_3);
						errormessage_tDBOutput_3 = sqle_tDBOutput_3.getMessage();
					}else{
						errormessage_tDBOutput_3 = e_tDBOutput_3.getMessage();
					}
			    	
			    	int countSum_tDBOutput_3 = 0;
					for(int countEach_tDBOutput_3: e_tDBOutput_3.getUpdateCounts()) {
						countSum_tDBOutput_3 += (countEach_tDBOutput_3 < 0 ? 0 : countEach_tDBOutput_3);
					}
					rowsToCommitCount_tDBOutput_3 += countSum_tDBOutput_3;
					
			    		insertedCount_tDBOutput_3 += countSum_tDBOutput_3;
			    	
			    	System.err.println(errormessage_tDBOutput_3);
			    	
				}
            }
                    if(rowsToCommitCount_tDBOutput_3 != 0){
                    	
                    }
                    conn_tDBOutput_3.commit();
                    if(rowsToCommitCount_tDBOutput_3 != 0){
                    	
                    	rowsToCommitCount_tDBOutput_3 = 0;
                    }
                    commitCounter_tDBOutput_3=0;
                }

 


	tos_count_tDBOutput_3++;

/**
 * [tDBOutput_3 main ] stop
 */
	
	/**
	 * [tDBOutput_3 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBOutput_3";

	

 



/**
 * [tDBOutput_3 process_data_begin ] stop
 */
	
	/**
	 * [tDBOutput_3 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBOutput_3";

	

 



/**
 * [tDBOutput_3 process_data_end ] stop
 */

} // End of branch "rejet_dup"




	
	/**
	 * [tMap_3 process_data_end ] start
	 */

	

	
	
	currentComponent="tMap_3";

	

 



/**
 * [tMap_3 process_data_end ] stop
 */

} // End of branch "row2"




	
	/**
	 * [tUniqRow_1 process_data_end ] start
	 */

	

	
	
	currentComponent="tUniqRow_1";

	

 



/**
 * [tUniqRow_1 process_data_end ] stop
 */

} // End of branch "valide"




// Start of branch "rejet"
if(rejet != null) { 



	
	/**
	 * [tDBOutput_1 main ] start
	 */

	

	
	
	currentComponent="tDBOutput_1";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"rejet"
						
						);
					}
					



        whetherReject_tDBOutput_1 = false;
                    if(rejet.lot_id == null) {
pstmt_tDBOutput_1.setNull(1, java.sql.Types.INTEGER);
} else {pstmt_tDBOutput_1.setLong(1, rejet.lot_id);
}

                    if(rejet.job == null) {
pstmt_tDBOutput_1.setNull(2, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_1.setString(2, rejet.job);
}

                    if(rejet.cible == null) {
pstmt_tDBOutput_1.setNull(3, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_1.setString(3, rejet.cible);
}

                    if(rejet.cause == null) {
pstmt_tDBOutput_1.setNull(4, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_1.setString(4, rejet.cause);
}

                    if(rejet.ligne_brute == null) {
pstmt_tDBOutput_1.setNull(5, java.sql.Types.VARCHAR);
} else {pstmt_tDBOutput_1.setString(5, rejet.ligne_brute);
}

			
    		pstmt_tDBOutput_1.addBatch();
    		nb_line_tDBOutput_1++;
    		  
    		  
    		  batchSizeCounter_tDBOutput_1++;
    		  
    			if ((batchSize_tDBOutput_1 > 0) && (batchSize_tDBOutput_1 <= batchSizeCounter_tDBOutput_1)) {
                try {
						int countSum_tDBOutput_1 = 0;
						    
						for(int countEach_tDBOutput_1: pstmt_tDBOutput_1.executeBatch()) {
							countSum_tDBOutput_1 += (countEach_tDBOutput_1 < 0 ? 0 : countEach_tDBOutput_1);
						}
				    	rowsToCommitCount_tDBOutput_1 += countSum_tDBOutput_1;
				    	
				    		insertedCount_tDBOutput_1 += countSum_tDBOutput_1;
				    	
            	    	batchSizeCounter_tDBOutput_1 = 0;
                }catch (java.sql.BatchUpdateException e_tDBOutput_1){
globalMap.put("tDBOutput_1_ERROR_MESSAGE",e_tDBOutput_1.getMessage());
				    	java.sql.SQLException ne_tDBOutput_1 = e_tDBOutput_1.getNextException(),sqle_tDBOutput_1=null;
				    	String errormessage_tDBOutput_1;
						if (ne_tDBOutput_1 != null) {
							// build new exception to provide the original cause
							sqle_tDBOutput_1 = new java.sql.SQLException(e_tDBOutput_1.getMessage() + "\ncaused by: " + ne_tDBOutput_1.getMessage(), ne_tDBOutput_1.getSQLState(), ne_tDBOutput_1.getErrorCode(), ne_tDBOutput_1);
							errormessage_tDBOutput_1 = sqle_tDBOutput_1.getMessage();
						}else{
							errormessage_tDBOutput_1 = e_tDBOutput_1.getMessage();
						}
				    	
				    	int countSum_tDBOutput_1 = 0;
						for(int countEach_tDBOutput_1: e_tDBOutput_1.getUpdateCounts()) {
							countSum_tDBOutput_1 += (countEach_tDBOutput_1 < 0 ? 0 : countEach_tDBOutput_1);
						}
						rowsToCommitCount_tDBOutput_1 += countSum_tDBOutput_1;
						
				    		insertedCount_tDBOutput_1 += countSum_tDBOutput_1;
				    	
				    	System.err.println(errormessage_tDBOutput_1);
				    	
					}
    			}
    		
    		    commitCounter_tDBOutput_1++;
                if(commitEvery_tDBOutput_1 <= commitCounter_tDBOutput_1) {
                if ((batchSize_tDBOutput_1 > 0) && (batchSizeCounter_tDBOutput_1 > 0)) {
                try {
                		int countSum_tDBOutput_1 = 0;
                		    
						for(int countEach_tDBOutput_1: pstmt_tDBOutput_1.executeBatch()) {
							countSum_tDBOutput_1 += (countEach_tDBOutput_1 < 0 ? 0 : countEach_tDBOutput_1);
						}
            	    	rowsToCommitCount_tDBOutput_1 += countSum_tDBOutput_1;
            	    	
            	    		insertedCount_tDBOutput_1 += countSum_tDBOutput_1;
            	    	
                batchSizeCounter_tDBOutput_1 = 0;
               }catch (java.sql.BatchUpdateException e_tDBOutput_1){
globalMap.put("tDBOutput_1_ERROR_MESSAGE",e_tDBOutput_1.getMessage());
			    	java.sql.SQLException ne_tDBOutput_1 = e_tDBOutput_1.getNextException(),sqle_tDBOutput_1=null;
			    	String errormessage_tDBOutput_1;
					if (ne_tDBOutput_1 != null) {
						// build new exception to provide the original cause
						sqle_tDBOutput_1 = new java.sql.SQLException(e_tDBOutput_1.getMessage() + "\ncaused by: " + ne_tDBOutput_1.getMessage(), ne_tDBOutput_1.getSQLState(), ne_tDBOutput_1.getErrorCode(), ne_tDBOutput_1);
						errormessage_tDBOutput_1 = sqle_tDBOutput_1.getMessage();
					}else{
						errormessage_tDBOutput_1 = e_tDBOutput_1.getMessage();
					}
			    	
			    	int countSum_tDBOutput_1 = 0;
					for(int countEach_tDBOutput_1: e_tDBOutput_1.getUpdateCounts()) {
						countSum_tDBOutput_1 += (countEach_tDBOutput_1 < 0 ? 0 : countEach_tDBOutput_1);
					}
					rowsToCommitCount_tDBOutput_1 += countSum_tDBOutput_1;
					
			    		insertedCount_tDBOutput_1 += countSum_tDBOutput_1;
			    	
			    	System.err.println(errormessage_tDBOutput_1);
			    	
				}
            }
                    if(rowsToCommitCount_tDBOutput_1 != 0){
                    	
                    }
                    conn_tDBOutput_1.commit();
                    if(rowsToCommitCount_tDBOutput_1 != 0){
                    	
                    	rowsToCommitCount_tDBOutput_1 = 0;
                    }
                    commitCounter_tDBOutput_1=0;
                }

 


	tos_count_tDBOutput_1++;

/**
 * [tDBOutput_1 main ] stop
 */
	
	/**
	 * [tDBOutput_1 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBOutput_1";

	

 



/**
 * [tDBOutput_1 process_data_begin ] stop
 */
	
	/**
	 * [tDBOutput_1 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBOutput_1";

	

 



/**
 * [tDBOutput_1 process_data_end ] stop
 */

} // End of branch "rejet"




	
	/**
	 * [tMap_1 process_data_end ] start
	 */

	

	
	
	currentComponent="tMap_1";

	

 



/**
 * [tMap_1 process_data_end ] stop
 */



	
	/**
	 * [tDBInput_1 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBInput_1";

	

 



/**
 * [tDBInput_1 process_data_end ] stop
 */
	
	/**
	 * [tDBInput_1 end ] start
	 */

	

	
	
	currentComponent="tDBInput_1";

	

	}
}finally{
	if (rs_tDBInput_1 != null) {
		rs_tDBInput_1.close();
	}
	if (stmt_tDBInput_1 != null) {
		stmt_tDBInput_1.close();
	}
	if(conn_tDBInput_1 != null && !conn_tDBInput_1.isClosed()) {
		
			conn_tDBInput_1.commit();
			
		
			conn_tDBInput_1.close();
			
			if("com.mysql.cj.jdbc.Driver".equals((String)globalMap.get("driverClass_"))
			    && routines.system.BundleUtils.inOSGi()) {
			        Class.forName("com.mysql.cj.jdbc.AbandonedConnectionCleanupThread").
			            getMethod("checkedShutdown").invoke(null, (Object[]) null);
			}
			
	}
	
}
globalMap.put("tDBInput_1_NB_LINE",nb_line_tDBInput_1);
 

ok_Hash.put("tDBInput_1", true);
end_Hash.put("tDBInput_1", System.currentTimeMillis());




/**
 * [tDBInput_1 end ] stop
 */

	
	/**
	 * [tMap_1 end ] start
	 */

	

	
	
	currentComponent="tMap_1";

	


// ###############################
// # Lookup hashes releasing
// ###############################      





				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"row1");
			  	}
			  	
 

ok_Hash.put("tMap_1", true);
end_Hash.put("tMap_1", System.currentTimeMillis());




/**
 * [tMap_1 end ] stop
 */

	
	/**
	 * [tUniqRow_1 end ] start
	 */

	

	
	
	currentComponent="tUniqRow_1";

	

globalMap.put("tUniqRow_1_NB_UNIQUES",nb_uniques_tUniqRow_1);
globalMap.put("tUniqRow_1_NB_DUPLICATES",nb_duplicates_tUniqRow_1);

				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"valide");
			  	}
			  	
 

ok_Hash.put("tUniqRow_1", true);
end_Hash.put("tUniqRow_1", System.currentTimeMillis());




/**
 * [tUniqRow_1 end ] stop
 */

	
	/**
	 * [tMap_2 end ] start
	 */

	

	
	
	currentComponent="tMap_2";

	


// ###############################
// # Lookup hashes releasing
					if(tHash_Lookup_row4 != null) {
						tHash_Lookup_row4.endGet();
					}
					globalMap.remove( "tHash_Lookup_row4" );

					
					
				
					if(tHash_Lookup_row5 != null) {
						tHash_Lookup_row5.endGet();
					}
					globalMap.remove( "tHash_Lookup_row5" );

					
					
				
// ###############################      





				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"row3");
			  	}
			  	
 

ok_Hash.put("tMap_2", true);
end_Hash.put("tMap_2", System.currentTimeMillis());




/**
 * [tMap_2 end ] stop
 */

	
	/**
	 * [tDBOutput_2 end ] start
	 */

	

	
	
	currentComponent="tDBOutput_2";

	



	    try {
				int countSum_tDBOutput_2 = 0;
				if (pstmt_tDBOutput_2 != null && batchSizeCounter_tDBOutput_2 > 0) {
						
					for(int countEach_tDBOutput_2: pstmt_tDBOutput_2.executeBatch()) {
						countSum_tDBOutput_2 += (countEach_tDBOutput_2 < 0 ? 0 : countEach_tDBOutput_2);
					}
					rowsToCommitCount_tDBOutput_2 += countSum_tDBOutput_2;
						
				}
		    	
		    		insertedCount_tDBOutput_2 += countSum_tDBOutput_2;
		    	
	    }catch (java.sql.BatchUpdateException e_tDBOutput_2){
globalMap.put("tDBOutput_2_ERROR_MESSAGE",e_tDBOutput_2.getMessage());
	    	java.sql.SQLException ne_tDBOutput_2 = e_tDBOutput_2.getNextException(),sqle_tDBOutput_2=null;
	    	String errormessage_tDBOutput_2;
			if (ne_tDBOutput_2 != null) {
				// build new exception to provide the original cause
				sqle_tDBOutput_2 = new java.sql.SQLException(e_tDBOutput_2.getMessage() + "\ncaused by: " + ne_tDBOutput_2.getMessage(), ne_tDBOutput_2.getSQLState(), ne_tDBOutput_2.getErrorCode(), ne_tDBOutput_2);
				errormessage_tDBOutput_2 = sqle_tDBOutput_2.getMessage();
			}else{
				errormessage_tDBOutput_2 = e_tDBOutput_2.getMessage();
			}
	    	
	    	int countSum_tDBOutput_2 = 0;
			for(int countEach_tDBOutput_2: e_tDBOutput_2.getUpdateCounts()) {
				countSum_tDBOutput_2 += (countEach_tDBOutput_2 < 0 ? 0 : countEach_tDBOutput_2);
			}
			rowsToCommitCount_tDBOutput_2 += countSum_tDBOutput_2;
			
	    		insertedCount_tDBOutput_2 += countSum_tDBOutput_2;
	    	
	    	System.err.println(errormessage_tDBOutput_2);
	    	
		}
	    
        if(pstmt_tDBOutput_2 != null) {
        		
            pstmt_tDBOutput_2.close();
            resourceMap.remove("pstmt_tDBOutput_2");
        }
    resourceMap.put("statementClosed_tDBOutput_2", true);
			if(rowsToCommitCount_tDBOutput_2 != 0){
				
			}
			conn_tDBOutput_2.commit();
			if(rowsToCommitCount_tDBOutput_2 != 0){
				
				rowsToCommitCount_tDBOutput_2 = 0;
			}
			commitCounter_tDBOutput_2 = 0;
		
    	conn_tDBOutput_2 .close();
    	
    	resourceMap.put("finish_tDBOutput_2", true);
    	

	nb_line_deleted_tDBOutput_2=nb_line_deleted_tDBOutput_2+ deletedCount_tDBOutput_2;
	nb_line_update_tDBOutput_2=nb_line_update_tDBOutput_2 + updatedCount_tDBOutput_2;
	nb_line_inserted_tDBOutput_2=nb_line_inserted_tDBOutput_2 + insertedCount_tDBOutput_2;
	nb_line_rejected_tDBOutput_2=nb_line_rejected_tDBOutput_2 + rejectedCount_tDBOutput_2;
	
        globalMap.put("tDBOutput_2_NB_LINE",nb_line_tDBOutput_2);
        globalMap.put("tDBOutput_2_NB_LINE_UPDATED",nb_line_update_tDBOutput_2);
        globalMap.put("tDBOutput_2_NB_LINE_INSERTED",nb_line_inserted_tDBOutput_2);
        globalMap.put("tDBOutput_2_NB_LINE_DELETED",nb_line_deleted_tDBOutput_2);
        globalMap.put("tDBOutput_2_NB_LINE_REJECTED", nb_line_rejected_tDBOutput_2);
    

	


				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"faits");
			  	}
			  	
 

ok_Hash.put("tDBOutput_2", true);
end_Hash.put("tDBOutput_2", System.currentTimeMillis());




/**
 * [tDBOutput_2 end ] stop
 */




	
	/**
	 * [tDBOutput_4 end ] start
	 */

	

	
	
	currentComponent="tDBOutput_4";

	



	    try {
				int countSum_tDBOutput_4 = 0;
				if (pstmt_tDBOutput_4 != null && batchSizeCounter_tDBOutput_4 > 0) {
						
					for(int countEach_tDBOutput_4: pstmt_tDBOutput_4.executeBatch()) {
						countSum_tDBOutput_4 += (countEach_tDBOutput_4 < 0 ? 0 : countEach_tDBOutput_4);
					}
					rowsToCommitCount_tDBOutput_4 += countSum_tDBOutput_4;
						
				}
		    	
		    		insertedCount_tDBOutput_4 += countSum_tDBOutput_4;
		    	
	    }catch (java.sql.BatchUpdateException e_tDBOutput_4){
globalMap.put("tDBOutput_4_ERROR_MESSAGE",e_tDBOutput_4.getMessage());
	    	java.sql.SQLException ne_tDBOutput_4 = e_tDBOutput_4.getNextException(),sqle_tDBOutput_4=null;
	    	String errormessage_tDBOutput_4;
			if (ne_tDBOutput_4 != null) {
				// build new exception to provide the original cause
				sqle_tDBOutput_4 = new java.sql.SQLException(e_tDBOutput_4.getMessage() + "\ncaused by: " + ne_tDBOutput_4.getMessage(), ne_tDBOutput_4.getSQLState(), ne_tDBOutput_4.getErrorCode(), ne_tDBOutput_4);
				errormessage_tDBOutput_4 = sqle_tDBOutput_4.getMessage();
			}else{
				errormessage_tDBOutput_4 = e_tDBOutput_4.getMessage();
			}
	    	
	    	int countSum_tDBOutput_4 = 0;
			for(int countEach_tDBOutput_4: e_tDBOutput_4.getUpdateCounts()) {
				countSum_tDBOutput_4 += (countEach_tDBOutput_4 < 0 ? 0 : countEach_tDBOutput_4);
			}
			rowsToCommitCount_tDBOutput_4 += countSum_tDBOutput_4;
			
	    		insertedCount_tDBOutput_4 += countSum_tDBOutput_4;
	    	
	    	System.err.println(errormessage_tDBOutput_4);
	    	
		}
	    
        if(pstmt_tDBOutput_4 != null) {
        		
            pstmt_tDBOutput_4.close();
            resourceMap.remove("pstmt_tDBOutput_4");
        }
    resourceMap.put("statementClosed_tDBOutput_4", true);
			if(rowsToCommitCount_tDBOutput_4 != 0){
				
			}
			conn_tDBOutput_4.commit();
			if(rowsToCommitCount_tDBOutput_4 != 0){
				
				rowsToCommitCount_tDBOutput_4 = 0;
			}
			commitCounter_tDBOutput_4 = 0;
		
    	conn_tDBOutput_4 .close();
    	
    	resourceMap.put("finish_tDBOutput_4", true);
    	

	nb_line_deleted_tDBOutput_4=nb_line_deleted_tDBOutput_4+ deletedCount_tDBOutput_4;
	nb_line_update_tDBOutput_4=nb_line_update_tDBOutput_4 + updatedCount_tDBOutput_4;
	nb_line_inserted_tDBOutput_4=nb_line_inserted_tDBOutput_4 + insertedCount_tDBOutput_4;
	nb_line_rejected_tDBOutput_4=nb_line_rejected_tDBOutput_4 + rejectedCount_tDBOutput_4;
	
        globalMap.put("tDBOutput_4_NB_LINE",nb_line_tDBOutput_4);
        globalMap.put("tDBOutput_4_NB_LINE_UPDATED",nb_line_update_tDBOutput_4);
        globalMap.put("tDBOutput_4_NB_LINE_INSERTED",nb_line_inserted_tDBOutput_4);
        globalMap.put("tDBOutput_4_NB_LINE_DELETED",nb_line_deleted_tDBOutput_4);
        globalMap.put("tDBOutput_4_NB_LINE_REJECTED", nb_line_rejected_tDBOutput_4);
    

	


				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"rejet_cle");
			  	}
			  	
 

ok_Hash.put("tDBOutput_4", true);
end_Hash.put("tDBOutput_4", System.currentTimeMillis());




/**
 * [tDBOutput_4 end ] stop
 */







	
	/**
	 * [tMap_3 end ] start
	 */

	

	
	
	currentComponent="tMap_3";

	


// ###############################
// # Lookup hashes releasing
// ###############################      





				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"row2");
			  	}
			  	
 

ok_Hash.put("tMap_3", true);
end_Hash.put("tMap_3", System.currentTimeMillis());




/**
 * [tMap_3 end ] stop
 */

	
	/**
	 * [tDBOutput_3 end ] start
	 */

	

	
	
	currentComponent="tDBOutput_3";

	



	    try {
				int countSum_tDBOutput_3 = 0;
				if (pstmt_tDBOutput_3 != null && batchSizeCounter_tDBOutput_3 > 0) {
						
					for(int countEach_tDBOutput_3: pstmt_tDBOutput_3.executeBatch()) {
						countSum_tDBOutput_3 += (countEach_tDBOutput_3 < 0 ? 0 : countEach_tDBOutput_3);
					}
					rowsToCommitCount_tDBOutput_3 += countSum_tDBOutput_3;
						
				}
		    	
		    		insertedCount_tDBOutput_3 += countSum_tDBOutput_3;
		    	
	    }catch (java.sql.BatchUpdateException e_tDBOutput_3){
globalMap.put("tDBOutput_3_ERROR_MESSAGE",e_tDBOutput_3.getMessage());
	    	java.sql.SQLException ne_tDBOutput_3 = e_tDBOutput_3.getNextException(),sqle_tDBOutput_3=null;
	    	String errormessage_tDBOutput_3;
			if (ne_tDBOutput_3 != null) {
				// build new exception to provide the original cause
				sqle_tDBOutput_3 = new java.sql.SQLException(e_tDBOutput_3.getMessage() + "\ncaused by: " + ne_tDBOutput_3.getMessage(), ne_tDBOutput_3.getSQLState(), ne_tDBOutput_3.getErrorCode(), ne_tDBOutput_3);
				errormessage_tDBOutput_3 = sqle_tDBOutput_3.getMessage();
			}else{
				errormessage_tDBOutput_3 = e_tDBOutput_3.getMessage();
			}
	    	
	    	int countSum_tDBOutput_3 = 0;
			for(int countEach_tDBOutput_3: e_tDBOutput_3.getUpdateCounts()) {
				countSum_tDBOutput_3 += (countEach_tDBOutput_3 < 0 ? 0 : countEach_tDBOutput_3);
			}
			rowsToCommitCount_tDBOutput_3 += countSum_tDBOutput_3;
			
	    		insertedCount_tDBOutput_3 += countSum_tDBOutput_3;
	    	
	    	System.err.println(errormessage_tDBOutput_3);
	    	
		}
	    
        if(pstmt_tDBOutput_3 != null) {
        		
            pstmt_tDBOutput_3.close();
            resourceMap.remove("pstmt_tDBOutput_3");
        }
    resourceMap.put("statementClosed_tDBOutput_3", true);
			if(rowsToCommitCount_tDBOutput_3 != 0){
				
			}
			conn_tDBOutput_3.commit();
			if(rowsToCommitCount_tDBOutput_3 != 0){
				
				rowsToCommitCount_tDBOutput_3 = 0;
			}
			commitCounter_tDBOutput_3 = 0;
		
    	conn_tDBOutput_3 .close();
    	
    	resourceMap.put("finish_tDBOutput_3", true);
    	

	nb_line_deleted_tDBOutput_3=nb_line_deleted_tDBOutput_3+ deletedCount_tDBOutput_3;
	nb_line_update_tDBOutput_3=nb_line_update_tDBOutput_3 + updatedCount_tDBOutput_3;
	nb_line_inserted_tDBOutput_3=nb_line_inserted_tDBOutput_3 + insertedCount_tDBOutput_3;
	nb_line_rejected_tDBOutput_3=nb_line_rejected_tDBOutput_3 + rejectedCount_tDBOutput_3;
	
        globalMap.put("tDBOutput_3_NB_LINE",nb_line_tDBOutput_3);
        globalMap.put("tDBOutput_3_NB_LINE_UPDATED",nb_line_update_tDBOutput_3);
        globalMap.put("tDBOutput_3_NB_LINE_INSERTED",nb_line_inserted_tDBOutput_3);
        globalMap.put("tDBOutput_3_NB_LINE_DELETED",nb_line_deleted_tDBOutput_3);
        globalMap.put("tDBOutput_3_NB_LINE_REJECTED", nb_line_rejected_tDBOutput_3);
    

	


				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"rejet_dup");
			  	}
			  	
 

ok_Hash.put("tDBOutput_3", true);
end_Hash.put("tDBOutput_3", System.currentTimeMillis());




/**
 * [tDBOutput_3 end ] stop
 */










	
	/**
	 * [tDBOutput_1 end ] start
	 */

	

	
	
	currentComponent="tDBOutput_1";

	



	    try {
				int countSum_tDBOutput_1 = 0;
				if (pstmt_tDBOutput_1 != null && batchSizeCounter_tDBOutput_1 > 0) {
						
					for(int countEach_tDBOutput_1: pstmt_tDBOutput_1.executeBatch()) {
						countSum_tDBOutput_1 += (countEach_tDBOutput_1 < 0 ? 0 : countEach_tDBOutput_1);
					}
					rowsToCommitCount_tDBOutput_1 += countSum_tDBOutput_1;
						
				}
		    	
		    		insertedCount_tDBOutput_1 += countSum_tDBOutput_1;
		    	
	    }catch (java.sql.BatchUpdateException e_tDBOutput_1){
globalMap.put("tDBOutput_1_ERROR_MESSAGE",e_tDBOutput_1.getMessage());
	    	java.sql.SQLException ne_tDBOutput_1 = e_tDBOutput_1.getNextException(),sqle_tDBOutput_1=null;
	    	String errormessage_tDBOutput_1;
			if (ne_tDBOutput_1 != null) {
				// build new exception to provide the original cause
				sqle_tDBOutput_1 = new java.sql.SQLException(e_tDBOutput_1.getMessage() + "\ncaused by: " + ne_tDBOutput_1.getMessage(), ne_tDBOutput_1.getSQLState(), ne_tDBOutput_1.getErrorCode(), ne_tDBOutput_1);
				errormessage_tDBOutput_1 = sqle_tDBOutput_1.getMessage();
			}else{
				errormessage_tDBOutput_1 = e_tDBOutput_1.getMessage();
			}
	    	
	    	int countSum_tDBOutput_1 = 0;
			for(int countEach_tDBOutput_1: e_tDBOutput_1.getUpdateCounts()) {
				countSum_tDBOutput_1 += (countEach_tDBOutput_1 < 0 ? 0 : countEach_tDBOutput_1);
			}
			rowsToCommitCount_tDBOutput_1 += countSum_tDBOutput_1;
			
	    		insertedCount_tDBOutput_1 += countSum_tDBOutput_1;
	    	
	    	System.err.println(errormessage_tDBOutput_1);
	    	
		}
	    
        if(pstmt_tDBOutput_1 != null) {
        		
            pstmt_tDBOutput_1.close();
            resourceMap.remove("pstmt_tDBOutput_1");
        }
    resourceMap.put("statementClosed_tDBOutput_1", true);
			if(rowsToCommitCount_tDBOutput_1 != 0){
				
			}
			conn_tDBOutput_1.commit();
			if(rowsToCommitCount_tDBOutput_1 != 0){
				
				rowsToCommitCount_tDBOutput_1 = 0;
			}
			commitCounter_tDBOutput_1 = 0;
		
    	conn_tDBOutput_1 .close();
    	
    	resourceMap.put("finish_tDBOutput_1", true);
    	

	nb_line_deleted_tDBOutput_1=nb_line_deleted_tDBOutput_1+ deletedCount_tDBOutput_1;
	nb_line_update_tDBOutput_1=nb_line_update_tDBOutput_1 + updatedCount_tDBOutput_1;
	nb_line_inserted_tDBOutput_1=nb_line_inserted_tDBOutput_1 + insertedCount_tDBOutput_1;
	nb_line_rejected_tDBOutput_1=nb_line_rejected_tDBOutput_1 + rejectedCount_tDBOutput_1;
	
        globalMap.put("tDBOutput_1_NB_LINE",nb_line_tDBOutput_1);
        globalMap.put("tDBOutput_1_NB_LINE_UPDATED",nb_line_update_tDBOutput_1);
        globalMap.put("tDBOutput_1_NB_LINE_INSERTED",nb_line_inserted_tDBOutput_1);
        globalMap.put("tDBOutput_1_NB_LINE_DELETED",nb_line_deleted_tDBOutput_1);
        globalMap.put("tDBOutput_1_NB_LINE_REJECTED", nb_line_rejected_tDBOutput_1);
    

	


				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"rejet");
			  	}
			  	
 

ok_Hash.put("tDBOutput_1", true);
end_Hash.put("tDBOutput_1", System.currentTimeMillis());




/**
 * [tDBOutput_1 end ] stop
 */






				}//end the resume

				
				    			if(resumeEntryMethodName == null || globalResumeTicket){
				    				resumeUtil.addLog("CHECKPOINT", "CONNECTION:SUBJOB_OK:tDBInput_1:OnSubjobOk", "", Thread.currentThread().getId() + "", "", "", "", "", "");
								}	    				    			
					    	
								if(execStat){    	
									runStat.updateStatOnConnection("OnSubjobOk2", 0, "ok");
								} 
							
							tDBRow_2Process(globalMap); 
						



	
			}catch(java.lang.Exception e){	
				
				TalendException te = new TalendException(e, currentComponent, globalMap);
				
				throw te;
			}catch(java.lang.Error error){	
				
					runStat.stopThreadStat();
				
				throw error;
			}finally{
				
					     			//free memory for "tMap_2"
					     			globalMap.remove("tHash_Lookup_row4"); 
				     			
					     			//free memory for "tMap_2"
					     			globalMap.remove("tHash_Lookup_row5"); 
				     			
				try{
					
	
	/**
	 * [tDBInput_1 finally ] start
	 */

	

	
	
	currentComponent="tDBInput_1";

	

 



/**
 * [tDBInput_1 finally ] stop
 */

	
	/**
	 * [tMap_1 finally ] start
	 */

	

	
	
	currentComponent="tMap_1";

	

 



/**
 * [tMap_1 finally ] stop
 */

	
	/**
	 * [tUniqRow_1 finally ] start
	 */

	

	
	
	currentComponent="tUniqRow_1";

	

 



/**
 * [tUniqRow_1 finally ] stop
 */

	
	/**
	 * [tMap_2 finally ] start
	 */

	

	
	
	currentComponent="tMap_2";

	

 



/**
 * [tMap_2 finally ] stop
 */

	
	/**
	 * [tDBOutput_2 finally ] start
	 */

	

	
	
	currentComponent="tDBOutput_2";

	



    try {
    if (resourceMap.get("statementClosed_tDBOutput_2") == null) {
                java.sql.PreparedStatement pstmtToClose_tDBOutput_2 = null;
                if ((pstmtToClose_tDBOutput_2 = (java.sql.PreparedStatement) resourceMap.remove("pstmt_tDBOutput_2")) != null) {
                    pstmtToClose_tDBOutput_2.close();
                }
    }
    } finally {
        if(resourceMap.get("finish_tDBOutput_2") == null){
            java.sql.Connection ctn_tDBOutput_2 = null;
            if((ctn_tDBOutput_2 = (java.sql.Connection)resourceMap.get("conn_tDBOutput_2")) != null){
                try {
                    ctn_tDBOutput_2.close();
                } catch (java.sql.SQLException sqlEx_tDBOutput_2) {
                    String errorMessage_tDBOutput_2 = "failed to close the connection in tDBOutput_2 :" + sqlEx_tDBOutput_2.getMessage();
                    System.err.println(errorMessage_tDBOutput_2);
                }
            }
        }
    }
 



/**
 * [tDBOutput_2 finally ] stop
 */




	
	/**
	 * [tDBOutput_4 finally ] start
	 */

	

	
	
	currentComponent="tDBOutput_4";

	



    try {
    if (resourceMap.get("statementClosed_tDBOutput_4") == null) {
                java.sql.PreparedStatement pstmtToClose_tDBOutput_4 = null;
                if ((pstmtToClose_tDBOutput_4 = (java.sql.PreparedStatement) resourceMap.remove("pstmt_tDBOutput_4")) != null) {
                    pstmtToClose_tDBOutput_4.close();
                }
    }
    } finally {
        if(resourceMap.get("finish_tDBOutput_4") == null){
            java.sql.Connection ctn_tDBOutput_4 = null;
            if((ctn_tDBOutput_4 = (java.sql.Connection)resourceMap.get("conn_tDBOutput_4")) != null){
                try {
                    ctn_tDBOutput_4.close();
                } catch (java.sql.SQLException sqlEx_tDBOutput_4) {
                    String errorMessage_tDBOutput_4 = "failed to close the connection in tDBOutput_4 :" + sqlEx_tDBOutput_4.getMessage();
                    System.err.println(errorMessage_tDBOutput_4);
                }
            }
        }
    }
 



/**
 * [tDBOutput_4 finally ] stop
 */







	
	/**
	 * [tMap_3 finally ] start
	 */

	

	
	
	currentComponent="tMap_3";

	

 



/**
 * [tMap_3 finally ] stop
 */

	
	/**
	 * [tDBOutput_3 finally ] start
	 */

	

	
	
	currentComponent="tDBOutput_3";

	



    try {
    if (resourceMap.get("statementClosed_tDBOutput_3") == null) {
                java.sql.PreparedStatement pstmtToClose_tDBOutput_3 = null;
                if ((pstmtToClose_tDBOutput_3 = (java.sql.PreparedStatement) resourceMap.remove("pstmt_tDBOutput_3")) != null) {
                    pstmtToClose_tDBOutput_3.close();
                }
    }
    } finally {
        if(resourceMap.get("finish_tDBOutput_3") == null){
            java.sql.Connection ctn_tDBOutput_3 = null;
            if((ctn_tDBOutput_3 = (java.sql.Connection)resourceMap.get("conn_tDBOutput_3")) != null){
                try {
                    ctn_tDBOutput_3.close();
                } catch (java.sql.SQLException sqlEx_tDBOutput_3) {
                    String errorMessage_tDBOutput_3 = "failed to close the connection in tDBOutput_3 :" + sqlEx_tDBOutput_3.getMessage();
                    System.err.println(errorMessage_tDBOutput_3);
                }
            }
        }
    }
 



/**
 * [tDBOutput_3 finally ] stop
 */










	
	/**
	 * [tDBOutput_1 finally ] start
	 */

	

	
	
	currentComponent="tDBOutput_1";

	



    try {
    if (resourceMap.get("statementClosed_tDBOutput_1") == null) {
                java.sql.PreparedStatement pstmtToClose_tDBOutput_1 = null;
                if ((pstmtToClose_tDBOutput_1 = (java.sql.PreparedStatement) resourceMap.remove("pstmt_tDBOutput_1")) != null) {
                    pstmtToClose_tDBOutput_1.close();
                }
    }
    } finally {
        if(resourceMap.get("finish_tDBOutput_1") == null){
            java.sql.Connection ctn_tDBOutput_1 = null;
            if((ctn_tDBOutput_1 = (java.sql.Connection)resourceMap.get("conn_tDBOutput_1")) != null){
                try {
                    ctn_tDBOutput_1.close();
                } catch (java.sql.SQLException sqlEx_tDBOutput_1) {
                    String errorMessage_tDBOutput_1 = "failed to close the connection in tDBOutput_1 :" + sqlEx_tDBOutput_1.getMessage();
                    System.err.println(errorMessage_tDBOutput_1);
                }
            }
        }
    }
 



/**
 * [tDBOutput_1 finally ] stop
 */






				}catch(java.lang.Exception e){	
					//ignore
				}catch(java.lang.Error error){
					//ignore
				}
				resourceMap = null;
			}
		

		globalMap.put("tDBInput_1_SUBPROCESS_STATE", 1);
	}
	

public void tDBRow_2Process(final java.util.Map<String, Object> globalMap) throws TalendException {
	globalMap.put("tDBRow_2_SUBPROCESS_STATE", 0);

 final boolean execStat = this.execStat;
	
		String iterateId = "";
	
	
	String currentComponent = "";
	java.util.Map<String, Object> resourceMap = new java.util.HashMap<String, Object>();

	try {
			// TDI-39566 avoid throwing an useless Exception
			boolean resumeIt = true;
			if (globalResumeTicket == false && resumeEntryMethodName != null) {
				String currentMethodName = new java.lang.Exception().getStackTrace()[0].getMethodName();
				resumeIt = resumeEntryMethodName.equals(currentMethodName);
			}
			if (resumeIt || globalResumeTicket) { //start the resume
				globalResumeTicket = true;





	
	/**
	 * [tDBRow_2 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBRow_2", false);
		start_Hash.put("tDBRow_2", System.currentTimeMillis());
		
	
	currentComponent="tDBRow_2";

	
		int tos_count_tDBRow_2 = 0;
		

	java.sql.Connection conn_tDBRow_2 = null;
	String query_tDBRow_2 = "";
	boolean whetherReject_tDBRow_2 = false;
			String driverClass_tDBRow_2 = "org.postgresql.Driver";
		    java.lang.Class jdbcclazz_tDBRow_2 = java.lang.Class.forName(driverClass_tDBRow_2);
		
				String url_tDBRow_2 = "jdbc:postgresql://"+context.firewatch_pg_Server+":"+context.firewatch_pg_Port+"/"+context.firewatch_pg_Database + "?" + context.firewatch_pg_AdditionalParams;
		
					String dbUser_tDBRow_2 = context.firewatch_pg_Login;
	        
            		
            		
            		
	final String decryptedPassword_tDBRow_2 = context.firewatch_pg_Password; 
        		   	
        	        String dbPwd_tDBRow_2 = decryptedPassword_tDBRow_2;
	        
					
			conn_tDBRow_2 = java.sql.DriverManager.getConnection(url_tDBRow_2,dbUser_tDBRow_2,dbPwd_tDBRow_2);
		
        resourceMap.put("conn_tDBRow_2", conn_tDBRow_2);
					if(conn_tDBRow_2.getAutoCommit()) {
						
				conn_tDBRow_2.setAutoCommit(false);
			
					}        
					int commitEvery_tDBRow_2 = 10000;
					int commitCounter_tDBRow_2 = 0;
				
        java.sql.Statement stmt_tDBRow_2 = conn_tDBRow_2.createStatement();
        resourceMap.put("stmt_tDBRow_2", stmt_tDBRow_2);


 



/**
 * [tDBRow_2 begin ] stop
 */
	
	/**
	 * [tDBRow_2 main ] start
	 */

	

	
	
	currentComponent="tDBRow_2";

	

query_tDBRow_2 = "UPDATE ops.lot l SET lignes_rejetees = r.n FROM (SELECT lot_id, count(*) n FROM ops.rejet WHERE cible = 'f_detection' G"
+"ROUP BY lot_id) r WHERE l.lot_id = r.lot_id;";
whetherReject_tDBRow_2 = false;
globalMap.put("tDBRow_2_QUERY",query_tDBRow_2);
try {
		stmt_tDBRow_2.execute(query_tDBRow_2);
		
	} catch (java.lang.Exception e) {
		whetherReject_tDBRow_2 = true;
		
				System.err.print(e.getMessage());
				globalMap.put("tDBRow_2_ERROR_MESSAGE", e.getMessage());
				
	}
	
		commitCounter_tDBRow_2++;
		if(commitEvery_tDBRow_2 <= commitCounter_tDBRow_2) {
			
			conn_tDBRow_2.commit();
			
			commitCounter_tDBRow_2=0;
		}
		

 


	tos_count_tDBRow_2++;

/**
 * [tDBRow_2 main ] stop
 */
	
	/**
	 * [tDBRow_2 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBRow_2";

	

 



/**
 * [tDBRow_2 process_data_begin ] stop
 */
	
	/**
	 * [tDBRow_2 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBRow_2";

	

 



/**
 * [tDBRow_2 process_data_end ] stop
 */
	
	/**
	 * [tDBRow_2 end ] start
	 */

	

	
	
	currentComponent="tDBRow_2";

	

	
        stmt_tDBRow_2.close();
        resourceMap.remove("stmt_tDBRow_2");
    resourceMap.put("statementClosed_tDBRow_2", true);
		if(commitEvery_tDBRow_2>commitCounter_tDBRow_2){

			
			conn_tDBRow_2.commit();
			
	
			commitCounter_tDBRow_2=0;
	
		}
			conn_tDBRow_2.close();
			
			if("com.mysql.cj.jdbc.Driver".equals((String)globalMap.get("driverClass_"))
			    && routines.system.BundleUtils.inOSGi()) {
			        Class.forName("com.mysql.cj.jdbc.AbandonedConnectionCleanupThread").
			            getMethod("checkedShutdown").invoke(null, (Object[]) null);
			}
			
    resourceMap.put("finish_tDBRow_2", true);
 

ok_Hash.put("tDBRow_2", true);
end_Hash.put("tDBRow_2", System.currentTimeMillis());




/**
 * [tDBRow_2 end ] stop
 */
				}//end the resume

				



	
			}catch(java.lang.Exception e){	
				
				TalendException te = new TalendException(e, currentComponent, globalMap);
				
				throw te;
			}catch(java.lang.Error error){	
				
					runStat.stopThreadStat();
				
				throw error;
			}finally{
				
				try{
					
	
	/**
	 * [tDBRow_2 finally ] start
	 */

	

	
	
	currentComponent="tDBRow_2";

	

try {
    if (resourceMap.get("statementClosed_tDBRow_2") == null) {
            java.sql.Statement stmtToClose_tDBRow_2 = null;
            if ((stmtToClose_tDBRow_2 = (java.sql.Statement) resourceMap.remove("stmt_tDBRow_2")) != null) {
                stmtToClose_tDBRow_2.close();
            }
    }
} finally {
        if(resourceMap.get("finish_tDBRow_2") == null){
            java.sql.Connection ctn_tDBRow_2 = null;
            if((ctn_tDBRow_2 = (java.sql.Connection)resourceMap.get("conn_tDBRow_2")) != null){
                try {
                    ctn_tDBRow_2.close();
                } catch (java.sql.SQLException sqlEx_tDBRow_2) {
                    String errorMessage_tDBRow_2 = "failed to close the connection in tDBRow_2 :" + sqlEx_tDBRow_2.getMessage();
                    System.err.println(errorMessage_tDBRow_2);
                }
            }
        }
    }
 



/**
 * [tDBRow_2 finally ] stop
 */
				}catch(java.lang.Exception e){	
					//ignore
				}catch(java.lang.Error error){
					//ignore
				}
				resourceMap = null;
			}
		

		globalMap.put("tDBRow_2_SUBPROCESS_STATE", 1);
	}
	


public static class row4Struct implements routines.system.IPersistableComparableLookupRow<row4Struct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];
	protected static final int DEFAULT_HASHCODE = 1;
    protected static final int PRIME = 31;
    protected int hashCode = DEFAULT_HASHCODE;
    public boolean hashCodeDirty = true;

    public String loopKey;



	
			    public Integer zone_key;

				public Integer getZone_key () {
					return this.zone_key;
				}
				
			    public String zone_code;

				public String getZone_code () {
					return this.zone_code;
				}
				


	@Override
	public int hashCode() {
		if (this.hashCodeDirty) {
			final int prime = PRIME;
			int result = DEFAULT_HASHCODE;
	
						result = prime * result + ((this.zone_code == null) ? 0 : this.zone_code.hashCode());
					
    		this.hashCode = result;
    		this.hashCodeDirty = false;
		}
		return this.hashCode;
	}

	@Override
	public boolean equals(Object obj) {
		if (this == obj) return true;
		if (obj == null) return false;
		if (getClass() != obj.getClass()) return false;
		final row4Struct other = (row4Struct) obj;
		
						if (this.zone_code == null) {
							if (other.zone_code != null)
								return false;
						
						} else if (!this.zone_code.equals(other.zone_code))
						
							return false;
					

		return true;
    }

	public void copyDataTo(row4Struct other) {

		other.zone_key = this.zone_key;
	            other.zone_code = this.zone_code;
	            
	}

	public void copyKeysDataTo(row4Struct other) {

		other.zone_code = this.zone_code;
	            	
	}



	private Integer readInteger(DataInputStream dis, ObjectInputStream ois) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
			intReturn = dis.readInt();
		}
		return intReturn;
	}
	
	private Integer readInteger(DataInputStream dis, org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		Integer intReturn;
        int length = 0;
        length = unmarshaller.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
			intReturn = unmarshaller.readInt();
		}
		return intReturn;
	}

	private void writeInteger(Integer intNum, DataOutputStream dos, ObjectOutputStream oos) throws IOException{
		if(intNum == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeInt(intNum);
    	}
	}
	
	private void writeInteger(Integer intNum, DataOutputStream dos,org.jboss.marshalling.Marshaller marshaller ) throws IOException{
		if(intNum == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeInt(intNum);
    	}
	}

	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readKeysData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.zone_code = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readKeysData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.zone_code = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeKeysData(ObjectOutputStream dos) {
        try {

		
					// String
				
						writeString(this.zone_code,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeKeysData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// String
				
						writeString(this.zone_code,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }



    /**
     * Fill Values data by reading ObjectInputStream.
     */
    public void readValuesData(DataInputStream dis, ObjectInputStream ois) {
        try {

			int length = 0;
		
						this.zone_key = readInteger(dis,ois);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

    }
    
    public void readValuesData(DataInputStream dis, org.jboss.marshalling.Unmarshaller objectIn) {
        try {
			int length = 0;
		
						this.zone_key = readInteger(dis,objectIn);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

    }

    /**
     * Return a byte array which represents Values data.
     */
    public void writeValuesData(DataOutputStream dos, ObjectOutputStream oos) {
        try {

		
					writeInteger(this.zone_key, dos, oos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        	}

    }
    
    public void writeValuesData(DataOutputStream dos, org.jboss.marshalling.Marshaller objectOut){
                try {

		
					writeInteger(this.zone_key, dos, objectOut);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        	}
    }


    
    public boolean supportMarshaller(){
        return true;
    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("zone_key="+String.valueOf(zone_key));
		sb.append(",zone_code="+zone_code);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(row4Struct other) {

		int returnValue = -1;
		
						returnValue = checkNullsAndCompare(this.zone_code, other.zone_code);
						if(returnValue != 0) {
							return returnValue;
						}

					
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}
public void tDBInput_2Process(final java.util.Map<String, Object> globalMap) throws TalendException {
	globalMap.put("tDBInput_2_SUBPROCESS_STATE", 0);

 final boolean execStat = this.execStat;
	
		String iterateId = "";
	
	
	String currentComponent = "";
	java.util.Map<String, Object> resourceMap = new java.util.HashMap<String, Object>();

	try {
			// TDI-39566 avoid throwing an useless Exception
			boolean resumeIt = true;
			if (globalResumeTicket == false && resumeEntryMethodName != null) {
				String currentMethodName = new java.lang.Exception().getStackTrace()[0].getMethodName();
				resumeIt = resumeEntryMethodName.equals(currentMethodName);
			}
			if (resumeIt || globalResumeTicket) { //start the resume
				globalResumeTicket = true;



		row4Struct row4 = new row4Struct();




	
	/**
	 * [tAdvancedHash_row4 begin ] start
	 */

	

	
		
		ok_Hash.put("tAdvancedHash_row4", false);
		start_Hash.put("tAdvancedHash_row4", System.currentTimeMillis());
		
	
	currentComponent="tAdvancedHash_row4";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"row4");
					}
				
		int tos_count_tAdvancedHash_row4 = 0;
		

			   		// connection name:row4
			   		// source node:tDBInput_2 - inputs:(after_tDBInput_1) outputs:(row4,row4) | target node:tAdvancedHash_row4 - inputs:(row4) outputs:()
			   		// linked node: tMap_2 - inputs:(row3,row4,row5) outputs:(faits,rejet_cle)
			   
			   		org.talend.designer.components.lookup.common.ICommonLookup.MATCHING_MODE matchingModeEnum_row4 = 
			   			org.talend.designer.components.lookup.common.ICommonLookup.MATCHING_MODE.UNIQUE_MATCH;
			   			
			   
	   			org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row4Struct> tHash_Lookup_row4 =org.talend.designer.components.lookup.memory.AdvancedMemoryLookup.
	   						<row4Struct>getLookup(matchingModeEnum_row4);
	   						   
		   	   	   globalMap.put("tHash_Lookup_row4", tHash_Lookup_row4);
		   	   	   
				
           

 



/**
 * [tAdvancedHash_row4 begin ] stop
 */



	
	/**
	 * [tDBInput_2 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBInput_2", false);
		start_Hash.put("tDBInput_2", System.currentTimeMillis());
		
	
	currentComponent="tDBInput_2";

	
		int tos_count_tDBInput_2 = 0;
		
	
    
	
		    int nb_line_tDBInput_2 = 0;
		    java.sql.Connection conn_tDBInput_2 = null;
				String driverClass_tDBInput_2 = "org.postgresql.Driver";
			    java.lang.Class jdbcclazz_tDBInput_2 = java.lang.Class.forName(driverClass_tDBInput_2);
				String dbUser_tDBInput_2 = context.firewatch_pg_Login;
				
				
	final String decryptedPassword_tDBInput_2 = context.firewatch_pg_Password; 
				
				String dbPwd_tDBInput_2 = decryptedPassword_tDBInput_2;
				
				String url_tDBInput_2 = "jdbc:postgresql://" + context.firewatch_pg_Server + ":" + context.firewatch_pg_Port + "/" + context.firewatch_pg_Database + "?" + context.firewatch_pg_AdditionalParams;
				
				conn_tDBInput_2 = java.sql.DriverManager.getConnection(url_tDBInput_2,dbUser_tDBInput_2,dbPwd_tDBInput_2);
		        
				conn_tDBInput_2.setAutoCommit(false);
			
		    
			java.sql.Statement stmt_tDBInput_2 = conn_tDBInput_2.createStatement();

		    String dbquery_tDBInput_2 = "SELECT zone_key, zone_code FROM dwh.d_zone";
		    

            	globalMap.put("tDBInput_2_QUERY",dbquery_tDBInput_2);
		    java.sql.ResultSet rs_tDBInput_2 = null;

		    try {
		    	rs_tDBInput_2 = stmt_tDBInput_2.executeQuery(dbquery_tDBInput_2);
		    	java.sql.ResultSetMetaData rsmd_tDBInput_2 = rs_tDBInput_2.getMetaData();
		    	int colQtyInRs_tDBInput_2 = rsmd_tDBInput_2.getColumnCount();

		    String tmpContent_tDBInput_2 = null;
		    
		    
		    while (rs_tDBInput_2.next()) {
		        nb_line_tDBInput_2++;
		        
							if(colQtyInRs_tDBInput_2 < 1) {
								row4.zone_key = null;
							} else {
		                          
            row4.zone_key = rs_tDBInput_2.getInt(1);
            if(rs_tDBInput_2.wasNull()){
                    row4.zone_key = null;
            }
		                    }
							if(colQtyInRs_tDBInput_2 < 2) {
								row4.zone_code = null;
							} else {
	                         		
        	row4.zone_code = routines.system.JDBCUtil.getString(rs_tDBInput_2, 2, false);
		                    }
					


 



/**
 * [tDBInput_2 begin ] stop
 */
	
	/**
	 * [tDBInput_2 main ] start
	 */

	

	
	
	currentComponent="tDBInput_2";

	

 


	tos_count_tDBInput_2++;

/**
 * [tDBInput_2 main ] stop
 */
	
	/**
	 * [tDBInput_2 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBInput_2";

	

 



/**
 * [tDBInput_2 process_data_begin ] stop
 */

	
	/**
	 * [tAdvancedHash_row4 main ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row4";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"row4"
						
						);
					}
					


			   
			   

					row4Struct row4_HashRow = new row4Struct();
		   	   	   
				
				row4_HashRow.zone_key = row4.zone_key;
				
				row4_HashRow.zone_code = row4.zone_code;
				
			tHash_Lookup_row4.put(row4_HashRow);
			
            




 


	tos_count_tAdvancedHash_row4++;

/**
 * [tAdvancedHash_row4 main ] stop
 */
	
	/**
	 * [tAdvancedHash_row4 process_data_begin ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row4";

	

 



/**
 * [tAdvancedHash_row4 process_data_begin ] stop
 */
	
	/**
	 * [tAdvancedHash_row4 process_data_end ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row4";

	

 



/**
 * [tAdvancedHash_row4 process_data_end ] stop
 */



	
	/**
	 * [tDBInput_2 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBInput_2";

	

 



/**
 * [tDBInput_2 process_data_end ] stop
 */
	
	/**
	 * [tDBInput_2 end ] start
	 */

	

	
	
	currentComponent="tDBInput_2";

	

	}
}finally{
	if (rs_tDBInput_2 != null) {
		rs_tDBInput_2.close();
	}
	if (stmt_tDBInput_2 != null) {
		stmt_tDBInput_2.close();
	}
	if(conn_tDBInput_2 != null && !conn_tDBInput_2.isClosed()) {
		
			conn_tDBInput_2.commit();
			
		
			conn_tDBInput_2.close();
			
			if("com.mysql.cj.jdbc.Driver".equals((String)globalMap.get("driverClass_"))
			    && routines.system.BundleUtils.inOSGi()) {
			        Class.forName("com.mysql.cj.jdbc.AbandonedConnectionCleanupThread").
			            getMethod("checkedShutdown").invoke(null, (Object[]) null);
			}
			
	}
	
}
globalMap.put("tDBInput_2_NB_LINE",nb_line_tDBInput_2);
 

ok_Hash.put("tDBInput_2", true);
end_Hash.put("tDBInput_2", System.currentTimeMillis());




/**
 * [tDBInput_2 end ] stop
 */

	
	/**
	 * [tAdvancedHash_row4 end ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row4";

	

tHash_Lookup_row4.endPut();

				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"row4");
			  	}
			  	
 

ok_Hash.put("tAdvancedHash_row4", true);
end_Hash.put("tAdvancedHash_row4", System.currentTimeMillis());




/**
 * [tAdvancedHash_row4 end ] stop
 */



				}//end the resume

				



	
			}catch(java.lang.Exception e){	
				
				TalendException te = new TalendException(e, currentComponent, globalMap);
				
				throw te;
			}catch(java.lang.Error error){	
				
					runStat.stopThreadStat();
				
				throw error;
			}finally{
				
				try{
					
	
	/**
	 * [tDBInput_2 finally ] start
	 */

	

	
	
	currentComponent="tDBInput_2";

	

 



/**
 * [tDBInput_2 finally ] stop
 */

	
	/**
	 * [tAdvancedHash_row4 finally ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row4";

	

 



/**
 * [tAdvancedHash_row4 finally ] stop
 */



				}catch(java.lang.Exception e){	
					//ignore
				}catch(java.lang.Error error){
					//ignore
				}
				resourceMap = null;
			}
		

		globalMap.put("tDBInput_2_SUBPROCESS_STATE", 1);
	}
	


public static class row5Struct implements routines.system.IPersistableComparableLookupRow<row5Struct> {
    final static byte[] commonByteArrayLock_LOCAL_PROJECT_J2_f_detection = new byte[0];
    static byte[] commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[0];
	protected static final int DEFAULT_HASHCODE = 1;
    protected static final int PRIME = 31;
    protected int hashCode = DEFAULT_HASHCODE;
    public boolean hashCodeDirty = true;

    public String loopKey;



	
			    public Integer satellite_key;

				public Integer getSatellite_key () {
					return this.satellite_key;
				}
				
			    public String satellite_code;

				public String getSatellite_code () {
					return this.satellite_code;
				}
				


	@Override
	public int hashCode() {
		if (this.hashCodeDirty) {
			final int prime = PRIME;
			int result = DEFAULT_HASHCODE;
	
						result = prime * result + ((this.satellite_code == null) ? 0 : this.satellite_code.hashCode());
					
    		this.hashCode = result;
    		this.hashCodeDirty = false;
		}
		return this.hashCode;
	}

	@Override
	public boolean equals(Object obj) {
		if (this == obj) return true;
		if (obj == null) return false;
		if (getClass() != obj.getClass()) return false;
		final row5Struct other = (row5Struct) obj;
		
						if (this.satellite_code == null) {
							if (other.satellite_code != null)
								return false;
						
						} else if (!this.satellite_code.equals(other.satellite_code))
						
							return false;
					

		return true;
    }

	public void copyDataTo(row5Struct other) {

		other.satellite_key = this.satellite_key;
	            other.satellite_code = this.satellite_code;
	            
	}

	public void copyKeysDataTo(row5Struct other) {

		other.satellite_code = this.satellite_code;
	            	
	}



	private Integer readInteger(DataInputStream dis, ObjectInputStream ois) throws IOException{
		Integer intReturn;
        int length = 0;
        length = dis.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
			intReturn = dis.readInt();
		}
		return intReturn;
	}
	
	private Integer readInteger(DataInputStream dis, org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		Integer intReturn;
        int length = 0;
        length = unmarshaller.readByte();
		if (length == -1) {
			intReturn = null;
		} else {
			intReturn = unmarshaller.readInt();
		}
		return intReturn;
	}

	private void writeInteger(Integer intNum, DataOutputStream dos, ObjectOutputStream oos) throws IOException{
		if(intNum == null) {
            dos.writeByte(-1);
		} else {
			dos.writeByte(0);
	    	dos.writeInt(intNum);
    	}
	}
	
	private void writeInteger(Integer intNum, DataOutputStream dos,org.jboss.marshalling.Marshaller marshaller ) throws IOException{
		if(intNum == null) {
			marshaller.writeByte(-1);
		} else {
			marshaller.writeByte(0);
			marshaller.writeInt(intNum);
    	}
	}

	private String readString(ObjectInputStream dis) throws IOException{
		String strReturn = null;
		int length = 0;
        length = dis.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			dis.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}
	
	private String readString(org.jboss.marshalling.Unmarshaller unmarshaller) throws IOException{
		String strReturn = null;
		int length = 0;
        length = unmarshaller.readInt();
		if (length == -1) {
			strReturn = null;
		} else {
			if(length > commonByteArray_LOCAL_PROJECT_J2_f_detection.length) {
				if(length < 1024 && commonByteArray_LOCAL_PROJECT_J2_f_detection.length == 0) {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[1024];
				} else {
   					commonByteArray_LOCAL_PROJECT_J2_f_detection = new byte[2 * length];
   				}
			}
			unmarshaller.readFully(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length);
			strReturn = new String(commonByteArray_LOCAL_PROJECT_J2_f_detection, 0, length, utf8Charset);
		}
		return strReturn;
	}

    private void writeString(String str, ObjectOutputStream dos) throws IOException{
		if(str == null) {
            dos.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
	    	dos.writeInt(byteArray.length);
			dos.write(byteArray);
    	}
    }
    
    private void writeString(String str, org.jboss.marshalling.Marshaller marshaller) throws IOException{
		if(str == null) {
			marshaller.writeInt(-1);
		} else {
            byte[] byteArray = str.getBytes(utf8Charset);
            marshaller.writeInt(byteArray.length);
            marshaller.write(byteArray);
    	}
    }

    public void readKeysData(ObjectInputStream dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.satellite_code = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }
    
    public void readKeysData(org.jboss.marshalling.Unmarshaller dis) {

		synchronized(commonByteArrayLock_LOCAL_PROJECT_J2_f_detection) {

        	try {

        		int length = 0;
		
					this.satellite_code = readString(dis);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

      }


    }

    public void writeKeysData(ObjectOutputStream dos) {
        try {

		
					// String
				
						writeString(this.satellite_code,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }
    
    public void writeKeysData(org.jboss.marshalling.Marshaller dos) {
        try {

		
					// String
				
						writeString(this.satellite_code,dos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        }


    }



    /**
     * Fill Values data by reading ObjectInputStream.
     */
    public void readValuesData(DataInputStream dis, ObjectInputStream ois) {
        try {

			int length = 0;
		
						this.satellite_key = readInteger(dis,ois);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

    }
    
    public void readValuesData(DataInputStream dis, org.jboss.marshalling.Unmarshaller objectIn) {
        try {
			int length = 0;
		
						this.satellite_key = readInteger(dis,objectIn);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);

		

        }

		

    }

    /**
     * Return a byte array which represents Values data.
     */
    public void writeValuesData(DataOutputStream dos, ObjectOutputStream oos) {
        try {

		
					writeInteger(this.satellite_key, dos, oos);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        	}

    }
    
    public void writeValuesData(DataOutputStream dos, org.jboss.marshalling.Marshaller objectOut){
                try {

		
					writeInteger(this.satellite_key, dos, objectOut);
					
        	} catch (IOException e) {
	            throw new RuntimeException(e);
        	}
    }


    
    public boolean supportMarshaller(){
        return true;
    }


    public String toString() {

		StringBuilder sb = new StringBuilder();
		sb.append(super.toString());
		sb.append("[");
		sb.append("satellite_key="+String.valueOf(satellite_key));
		sb.append(",satellite_code="+satellite_code);
	    sb.append("]");

	    return sb.toString();
    }

    /**
     * Compare keys
     */
    public int compareTo(row5Struct other) {

		int returnValue = -1;
		
						returnValue = checkNullsAndCompare(this.satellite_code, other.satellite_code);
						if(returnValue != 0) {
							return returnValue;
						}

					
	    return returnValue;
    }


    private int checkNullsAndCompare(Object object1, Object object2) {
        int returnValue = 0;
		if (object1 instanceof Comparable && object2 instanceof Comparable) {
            returnValue = ((Comparable) object1).compareTo(object2);
        } else if (object1 != null && object2 != null) {
            returnValue = compareStrings(object1.toString(), object2.toString());
        } else if (object1 == null && object2 != null) {
            returnValue = 1;
        } else if (object1 != null && object2 == null) {
            returnValue = -1;
        } else {
            returnValue = 0;
        }

        return returnValue;
    }

    private int compareStrings(String string1, String string2) {
        return string1.compareTo(string2);
    }


}
public void tDBInput_3Process(final java.util.Map<String, Object> globalMap) throws TalendException {
	globalMap.put("tDBInput_3_SUBPROCESS_STATE", 0);

 final boolean execStat = this.execStat;
	
		String iterateId = "";
	
	
	String currentComponent = "";
	java.util.Map<String, Object> resourceMap = new java.util.HashMap<String, Object>();

	try {
			// TDI-39566 avoid throwing an useless Exception
			boolean resumeIt = true;
			if (globalResumeTicket == false && resumeEntryMethodName != null) {
				String currentMethodName = new java.lang.Exception().getStackTrace()[0].getMethodName();
				resumeIt = resumeEntryMethodName.equals(currentMethodName);
			}
			if (resumeIt || globalResumeTicket) { //start the resume
				globalResumeTicket = true;



		row5Struct row5 = new row5Struct();




	
	/**
	 * [tAdvancedHash_row5 begin ] start
	 */

	

	
		
		ok_Hash.put("tAdvancedHash_row5", false);
		start_Hash.put("tAdvancedHash_row5", System.currentTimeMillis());
		
	
	currentComponent="tAdvancedHash_row5";

	
					if(execStat) {
						runStat.updateStatOnConnection(resourceMap,iterateId,0,0,"row5");
					}
				
		int tos_count_tAdvancedHash_row5 = 0;
		

			   		// connection name:row5
			   		// source node:tDBInput_3 - inputs:(after_tDBInput_1) outputs:(row5,row5) | target node:tAdvancedHash_row5 - inputs:(row5) outputs:()
			   		// linked node: tMap_2 - inputs:(row3,row4,row5) outputs:(faits,rejet_cle)
			   
			   		org.talend.designer.components.lookup.common.ICommonLookup.MATCHING_MODE matchingModeEnum_row5 = 
			   			org.talend.designer.components.lookup.common.ICommonLookup.MATCHING_MODE.UNIQUE_MATCH;
			   			
			   
	   			org.talend.designer.components.lookup.memory.AdvancedMemoryLookup<row5Struct> tHash_Lookup_row5 =org.talend.designer.components.lookup.memory.AdvancedMemoryLookup.
	   						<row5Struct>getLookup(matchingModeEnum_row5);
	   						   
		   	   	   globalMap.put("tHash_Lookup_row5", tHash_Lookup_row5);
		   	   	   
				
           

 



/**
 * [tAdvancedHash_row5 begin ] stop
 */



	
	/**
	 * [tDBInput_3 begin ] start
	 */

	

	
		
		ok_Hash.put("tDBInput_3", false);
		start_Hash.put("tDBInput_3", System.currentTimeMillis());
		
	
	currentComponent="tDBInput_3";

	
		int tos_count_tDBInput_3 = 0;
		
	
    
	
		    int nb_line_tDBInput_3 = 0;
		    java.sql.Connection conn_tDBInput_3 = null;
				String driverClass_tDBInput_3 = "org.postgresql.Driver";
			    java.lang.Class jdbcclazz_tDBInput_3 = java.lang.Class.forName(driverClass_tDBInput_3);
				String dbUser_tDBInput_3 = context.firewatch_pg_Login;
				
				
	final String decryptedPassword_tDBInput_3 = context.firewatch_pg_Password; 
				
				String dbPwd_tDBInput_3 = decryptedPassword_tDBInput_3;
				
				String url_tDBInput_3 = "jdbc:postgresql://" + context.firewatch_pg_Server + ":" + context.firewatch_pg_Port + "/" + context.firewatch_pg_Database + "?" + context.firewatch_pg_AdditionalParams;
				
				conn_tDBInput_3 = java.sql.DriverManager.getConnection(url_tDBInput_3,dbUser_tDBInput_3,dbPwd_tDBInput_3);
		        
				conn_tDBInput_3.setAutoCommit(false);
			
		    
			java.sql.Statement stmt_tDBInput_3 = conn_tDBInput_3.createStatement();

		    String dbquery_tDBInput_3 = "SELECT satellite_key, satellite_code FROM dwh.d_satellite";
		    

            	globalMap.put("tDBInput_3_QUERY",dbquery_tDBInput_3);
		    java.sql.ResultSet rs_tDBInput_3 = null;

		    try {
		    	rs_tDBInput_3 = stmt_tDBInput_3.executeQuery(dbquery_tDBInput_3);
		    	java.sql.ResultSetMetaData rsmd_tDBInput_3 = rs_tDBInput_3.getMetaData();
		    	int colQtyInRs_tDBInput_3 = rsmd_tDBInput_3.getColumnCount();

		    String tmpContent_tDBInput_3 = null;
		    
		    
		    while (rs_tDBInput_3.next()) {
		        nb_line_tDBInput_3++;
		        
							if(colQtyInRs_tDBInput_3 < 1) {
								row5.satellite_key = null;
							} else {
		                          
            row5.satellite_key = rs_tDBInput_3.getInt(1);
            if(rs_tDBInput_3.wasNull()){
                    row5.satellite_key = null;
            }
		                    }
							if(colQtyInRs_tDBInput_3 < 2) {
								row5.satellite_code = null;
							} else {
	                         		
        	row5.satellite_code = routines.system.JDBCUtil.getString(rs_tDBInput_3, 2, false);
		                    }
					


 



/**
 * [tDBInput_3 begin ] stop
 */
	
	/**
	 * [tDBInput_3 main ] start
	 */

	

	
	
	currentComponent="tDBInput_3";

	

 


	tos_count_tDBInput_3++;

/**
 * [tDBInput_3 main ] stop
 */
	
	/**
	 * [tDBInput_3 process_data_begin ] start
	 */

	

	
	
	currentComponent="tDBInput_3";

	

 



/**
 * [tDBInput_3 process_data_begin ] stop
 */

	
	/**
	 * [tAdvancedHash_row5 main ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row5";

	
					if(execStat){
						runStat.updateStatOnConnection(iterateId,1,1
						
							,"row5"
						
						);
					}
					


			   
			   

					row5Struct row5_HashRow = new row5Struct();
		   	   	   
				
				row5_HashRow.satellite_key = row5.satellite_key;
				
				row5_HashRow.satellite_code = row5.satellite_code;
				
			tHash_Lookup_row5.put(row5_HashRow);
			
            




 


	tos_count_tAdvancedHash_row5++;

/**
 * [tAdvancedHash_row5 main ] stop
 */
	
	/**
	 * [tAdvancedHash_row5 process_data_begin ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row5";

	

 



/**
 * [tAdvancedHash_row5 process_data_begin ] stop
 */
	
	/**
	 * [tAdvancedHash_row5 process_data_end ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row5";

	

 



/**
 * [tAdvancedHash_row5 process_data_end ] stop
 */



	
	/**
	 * [tDBInput_3 process_data_end ] start
	 */

	

	
	
	currentComponent="tDBInput_3";

	

 



/**
 * [tDBInput_3 process_data_end ] stop
 */
	
	/**
	 * [tDBInput_3 end ] start
	 */

	

	
	
	currentComponent="tDBInput_3";

	

	}
}finally{
	if (rs_tDBInput_3 != null) {
		rs_tDBInput_3.close();
	}
	if (stmt_tDBInput_3 != null) {
		stmt_tDBInput_3.close();
	}
	if(conn_tDBInput_3 != null && !conn_tDBInput_3.isClosed()) {
		
			conn_tDBInput_3.commit();
			
		
			conn_tDBInput_3.close();
			
			if("com.mysql.cj.jdbc.Driver".equals((String)globalMap.get("driverClass_"))
			    && routines.system.BundleUtils.inOSGi()) {
			        Class.forName("com.mysql.cj.jdbc.AbandonedConnectionCleanupThread").
			            getMethod("checkedShutdown").invoke(null, (Object[]) null);
			}
			
	}
	
}
globalMap.put("tDBInput_3_NB_LINE",nb_line_tDBInput_3);
 

ok_Hash.put("tDBInput_3", true);
end_Hash.put("tDBInput_3", System.currentTimeMillis());




/**
 * [tDBInput_3 end ] stop
 */

	
	/**
	 * [tAdvancedHash_row5 end ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row5";

	

tHash_Lookup_row5.endPut();

				if(execStat){
			  		runStat.updateStat(resourceMap,iterateId,2,0,"row5");
			  	}
			  	
 

ok_Hash.put("tAdvancedHash_row5", true);
end_Hash.put("tAdvancedHash_row5", System.currentTimeMillis());




/**
 * [tAdvancedHash_row5 end ] stop
 */



				}//end the resume

				



	
			}catch(java.lang.Exception e){	
				
				TalendException te = new TalendException(e, currentComponent, globalMap);
				
				throw te;
			}catch(java.lang.Error error){	
				
					runStat.stopThreadStat();
				
				throw error;
			}finally{
				
				try{
					
	
	/**
	 * [tDBInput_3 finally ] start
	 */

	

	
	
	currentComponent="tDBInput_3";

	

 



/**
 * [tDBInput_3 finally ] stop
 */

	
	/**
	 * [tAdvancedHash_row5 finally ] start
	 */

	

	
	
	currentComponent="tAdvancedHash_row5";

	

 



/**
 * [tAdvancedHash_row5 finally ] stop
 */



				}catch(java.lang.Exception e){	
					//ignore
				}catch(java.lang.Error error){
					//ignore
				}
				resourceMap = null;
			}
		

		globalMap.put("tDBInput_3_SUBPROCESS_STATE", 1);
	}
	
    public String resuming_logs_dir_path = null;
    public String resuming_checkpoint_path = null;
    public String parent_part_launcher = null;
    private String resumeEntryMethodName = null;
    private boolean globalResumeTicket = false;

    public boolean watch = false;
    // portStats is null, it means don't execute the statistics
    public Integer portStats = null;
    public int portTraces = 4334;
    public String clientHost;
    public String defaultClientHost = "localhost";
    public String contextStr = "Default";
    public boolean isDefaultContext = true;
    public String pid = "0";
    public String rootPid = null;
    public String fatherPid = null;
    public String fatherNode = null;
    public long startTime = 0;
    public boolean isChildJob = false;
    public String log4jLevel = "";
    
    private boolean enableLogStash;

    private boolean execStat = true;

    private ThreadLocal<java.util.Map<String, String>> threadLocal = new ThreadLocal<java.util.Map<String, String>>() {
        protected java.util.Map<String, String> initialValue() {
            java.util.Map<String,String> threadRunResultMap = new java.util.HashMap<String, String>();
            threadRunResultMap.put("errorCode", null);
            threadRunResultMap.put("status", "");
            return threadRunResultMap;
        };
    };


    protected PropertiesWithType context_param = new PropertiesWithType();
    public java.util.Map<String, Object> parentContextMap = new java.util.HashMap<String, Object>();

    public String status= "";
    

    public static void main(String[] args){
        final J2_f_detection J2_f_detectionClass = new J2_f_detection();

        int exitCode = J2_f_detectionClass.runJobInTOS(args);

        System.exit(exitCode);
    }


    public String[][] runJob(String[] args) {

        int exitCode = runJobInTOS(args);
        String[][] bufferValue = new String[][] { { Integer.toString(exitCode) } };

        return bufferValue;
    }

    public boolean hastBufferOutputComponent() {
		boolean hastBufferOutput = false;
    	
        return hastBufferOutput;
    }

    public int runJobInTOS(String[] args) {
	   	// reset status
	   	status = "";
	   	
        String lastStr = "";
        for (String arg : args) {
            if (arg.equalsIgnoreCase("--context_param")) {
                lastStr = arg;
            } else if (lastStr.equals("")) {
                evalParam(arg);
            } else {
                evalParam(lastStr + " " + arg);
                lastStr = "";
            }
        }
        enableLogStash = "true".equalsIgnoreCase(System.getProperty("audit.enabled"));

    	
    	

        if(clientHost == null) {
            clientHost = defaultClientHost;
        }

        if(pid == null || "0".equals(pid)) {
            pid = TalendString.getAsciiRandomString(6);
        }

        if (rootPid==null) {
            rootPid = pid;
        }
        if (fatherPid==null) {
            fatherPid = pid;
        }else{
            isChildJob = true;
        }

        if (portStats != null) {
            // portStats = -1; //for testing
            if (portStats < 0 || portStats > 65535) {
                // issue:10869, the portStats is invalid, so this client socket can't open
                System.err.println("The statistics socket port " + portStats + " is invalid.");
                execStat = false;
            }
        } else {
            execStat = false;
        }
        boolean inOSGi = routines.system.BundleUtils.inOSGi();

        if (inOSGi) {
            java.util.Dictionary<String, Object> jobProperties = routines.system.BundleUtils.getJobProperties(jobName);

            if (jobProperties != null && jobProperties.get("context") != null) {
                contextStr = (String)jobProperties.get("context");
            }
        }

        try {
            //call job/subjob with an existing context, like: --context=production. if without this parameter, there will use the default context instead.
            java.io.InputStream inContext = J2_f_detection.class.getClassLoader().getResourceAsStream("local_project/j2_f_detection_0_1/contexts/" + contextStr + ".properties");
            if (inContext == null) {
                inContext = J2_f_detection.class.getClassLoader().getResourceAsStream("config/contexts/" + contextStr + ".properties");
            }
            if (inContext != null) {
                try {
                    //defaultProps is in order to keep the original context value
                    if(context != null && context.isEmpty()) {
	                defaultProps.load(inContext);
	                context = new ContextProperties(defaultProps);
                    }
                } finally {
                    inContext.close();
                }
            } else if (!isDefaultContext) {
                //print info and job continue to run, for case: context_param is not empty.
                System.err.println("Could not find the context " + contextStr);
            }

            if(!context_param.isEmpty()) {
                context.putAll(context_param);
				//set types for params from parentJobs
				for (Object key: context_param.keySet()){
					String context_key = key.toString();
					String context_type = context_param.getContextType(context_key);
					context.setContextType(context_key, context_type);

				}
            }
            class ContextProcessing {
                private void processContext_0() {
                        context.setContextType("firewatch_pg_Server", "id_String");
                        if(context.getStringValue("firewatch_pg_Server") == null) {
                            context.firewatch_pg_Server = null;
                        } else {
                            context.firewatch_pg_Server=(String) context.getProperty("firewatch_pg_Server");
                        }
                        context.setContextType("firewatch_pg_Schema", "id_String");
                        if(context.getStringValue("firewatch_pg_Schema") == null) {
                            context.firewatch_pg_Schema = null;
                        } else {
                            context.firewatch_pg_Schema=(String) context.getProperty("firewatch_pg_Schema");
                        }
                        context.setContextType("firewatch_pg_AdditionalParams", "id_String");
                        if(context.getStringValue("firewatch_pg_AdditionalParams") == null) {
                            context.firewatch_pg_AdditionalParams = null;
                        } else {
                            context.firewatch_pg_AdditionalParams=(String) context.getProperty("firewatch_pg_AdditionalParams");
                        }
                        context.setContextType("firewatch_pg_Password", "id_Password");
                        if(context.getStringValue("firewatch_pg_Password") == null) {
                            context.firewatch_pg_Password = null;
                        } else {
                            String pwd_firewatch_pg_Password_value = context.getProperty("firewatch_pg_Password");
                            context.firewatch_pg_Password = null;
                            if(pwd_firewatch_pg_Password_value!=null) {
                                if(context_param.containsKey("firewatch_pg_Password")) {//no need to decrypt if it come from program argument or parent job runtime
                                    context.firewatch_pg_Password = pwd_firewatch_pg_Password_value;
                                } else if (!pwd_firewatch_pg_Password_value.isEmpty()) {
                                    try {
                                        context.firewatch_pg_Password = routines.system.PasswordEncryptUtil.decryptPassword(pwd_firewatch_pg_Password_value);
                                        context.put("firewatch_pg_Password",context.firewatch_pg_Password);
                                    } catch (java.lang.RuntimeException e) {
                                        //do nothing
                                    }
                                }
                            }
                        }
                        context.setContextType("firewatch_pg_Login", "id_String");
                        if(context.getStringValue("firewatch_pg_Login") == null) {
                            context.firewatch_pg_Login = null;
                        } else {
                            context.firewatch_pg_Login=(String) context.getProperty("firewatch_pg_Login");
                        }
                        context.setContextType("firewatch_pg_Port", "id_String");
                        if(context.getStringValue("firewatch_pg_Port") == null) {
                            context.firewatch_pg_Port = null;
                        } else {
                            context.firewatch_pg_Port=(String) context.getProperty("firewatch_pg_Port");
                        }
                        context.setContextType("firewatch_pg_Database", "id_String");
                        if(context.getStringValue("firewatch_pg_Database") == null) {
                            context.firewatch_pg_Database = null;
                        } else {
                            context.firewatch_pg_Database=(String) context.getProperty("firewatch_pg_Database");
                        }
                        context.setContextType("db_host", "id_String");
                        if(context.getStringValue("db_host") == null) {
                            context.db_host = null;
                        } else {
                            context.db_host=(String) context.getProperty("db_host");
                        }
                        context.setContextType("db_name", "id_String");
                        if(context.getStringValue("db_name") == null) {
                            context.db_name = null;
                        } else {
                            context.db_name=(String) context.getProperty("db_name");
                        }
                        context.setContextType("db_pass", "id_String");
                        if(context.getStringValue("db_pass") == null) {
                            context.db_pass = null;
                        } else {
                            context.db_pass=(String) context.getProperty("db_pass");
                        }
                        context.setContextType("db_port", "id_String");
                        if(context.getStringValue("db_port") == null) {
                            context.db_port = null;
                        } else {
                            context.db_port=(String) context.getProperty("db_port");
                        }
                        context.setContextType("db_user", "id_String");
                        if(context.getStringValue("db_user") == null) {
                            context.db_user = null;
                        } else {
                            context.db_user=(String) context.getProperty("db_user");
                        }
                        context.setContextType("dossier_geo", "id_String");
                        if(context.getStringValue("dossier_geo") == null) {
                            context.dossier_geo = null;
                        } else {
                            context.dossier_geo=(String) context.getProperty("dossier_geo");
                        }
                        context.setContextType("dossier_meteo", "id_String");
                        if(context.getStringValue("dossier_meteo") == null) {
                            context.dossier_meteo = null;
                        } else {
                            context.dossier_meteo=(String) context.getProperty("dossier_meteo");
                        }
                        context.setContextType("dossier_nasa", "id_String");
                        if(context.getStringValue("dossier_nasa") == null) {
                            context.dossier_nasa = null;
                        } else {
                            context.dossier_nasa=(String) context.getProperty("dossier_nasa");
                        }
                        context.setContextType("masque_test", "id_String");
                        if(context.getStringValue("masque_test") == null) {
                            context.masque_test = null;
                        } else {
                            context.masque_test=(String) context.getProperty("masque_test");
                        }
                        context.setContextType("max_lignes", "id_Integer");
                        if(context.getStringValue("max_lignes") == null) {
                            context.max_lignes = null;
                        } else {
                            try{
                                context.max_lignes=routines.system.ParserUtils.parseTo_Integer (context.getProperty("max_lignes"));
                            } catch(NumberFormatException e){
                                System.err.println(String.format("Null value will be used for context parameter %s: %s", "max_lignes", e.getMessage()));
                                context.max_lignes=null;
                            }
                        }
                } 
                public void processAllContext() {
                        processContext_0();
                }
            }

            new ContextProcessing().processAllContext();
        } catch (java.io.IOException ie) {
            System.err.println("Could not load context "+contextStr);
            ie.printStackTrace();
        }

        // get context value from parent directly
        if (parentContextMap != null && !parentContextMap.isEmpty()) {if (parentContextMap.containsKey("firewatch_pg_Server")) {
                context.firewatch_pg_Server = (String) parentContextMap.get("firewatch_pg_Server");
            }if (parentContextMap.containsKey("firewatch_pg_Schema")) {
                context.firewatch_pg_Schema = (String) parentContextMap.get("firewatch_pg_Schema");
            }if (parentContextMap.containsKey("firewatch_pg_AdditionalParams")) {
                context.firewatch_pg_AdditionalParams = (String) parentContextMap.get("firewatch_pg_AdditionalParams");
            }if (parentContextMap.containsKey("firewatch_pg_Password")) {
                context.firewatch_pg_Password = (java.lang.String) parentContextMap.get("firewatch_pg_Password");
            }if (parentContextMap.containsKey("firewatch_pg_Login")) {
                context.firewatch_pg_Login = (String) parentContextMap.get("firewatch_pg_Login");
            }if (parentContextMap.containsKey("firewatch_pg_Port")) {
                context.firewatch_pg_Port = (String) parentContextMap.get("firewatch_pg_Port");
            }if (parentContextMap.containsKey("firewatch_pg_Database")) {
                context.firewatch_pg_Database = (String) parentContextMap.get("firewatch_pg_Database");
            }if (parentContextMap.containsKey("db_host")) {
                context.db_host = (String) parentContextMap.get("db_host");
            }if (parentContextMap.containsKey("db_name")) {
                context.db_name = (String) parentContextMap.get("db_name");
            }if (parentContextMap.containsKey("db_pass")) {
                context.db_pass = (String) parentContextMap.get("db_pass");
            }if (parentContextMap.containsKey("db_port")) {
                context.db_port = (String) parentContextMap.get("db_port");
            }if (parentContextMap.containsKey("db_user")) {
                context.db_user = (String) parentContextMap.get("db_user");
            }if (parentContextMap.containsKey("dossier_geo")) {
                context.dossier_geo = (String) parentContextMap.get("dossier_geo");
            }if (parentContextMap.containsKey("dossier_meteo")) {
                context.dossier_meteo = (String) parentContextMap.get("dossier_meteo");
            }if (parentContextMap.containsKey("dossier_nasa")) {
                context.dossier_nasa = (String) parentContextMap.get("dossier_nasa");
            }if (parentContextMap.containsKey("masque_test")) {
                context.masque_test = (String) parentContextMap.get("masque_test");
            }if (parentContextMap.containsKey("max_lignes")) {
                context.max_lignes = (Integer) parentContextMap.get("max_lignes");
            }
        }

        //Resume: init the resumeUtil
        resumeEntryMethodName = ResumeUtil.getResumeEntryMethodName(resuming_checkpoint_path);
        resumeUtil = new ResumeUtil(resuming_logs_dir_path, isChildJob, rootPid);
        resumeUtil.initCommonInfo(pid, rootPid, fatherPid, projectName, jobName, contextStr, jobVersion);

		List<String> parametersToEncrypt = new java.util.ArrayList<String>();
			parametersToEncrypt.add("firewatch_pg_Password");
        //Resume: jobStart
        resumeUtil.addLog("JOB_STARTED", "JOB:" + jobName, parent_part_launcher, Thread.currentThread().getId() + "", "","","","",resumeUtil.convertToJsonText(context,parametersToEncrypt));

if(execStat) {
    try {
        runStat.openSocket(!isChildJob);
        runStat.setAllPID(rootPid, fatherPid, pid, jobName);
        runStat.startThreadStat(clientHost, portStats);
        runStat.updateStatOnJob(RunStat.JOBSTART, fatherNode);
    } catch (java.io.IOException ioException) {
        ioException.printStackTrace();
    }
}



	
	    java.util.concurrent.ConcurrentHashMap<Object, Object> concurrentHashMap = new java.util.concurrent.ConcurrentHashMap<Object, Object>();
	    globalMap.put("concurrentHashMap", concurrentHashMap);
	

    long startUsedMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
    long endUsedMemory = 0;
    long end = 0;

    startTime = System.currentTimeMillis();


this.globalResumeTicket = true;//to run tPreJob





this.globalResumeTicket = false;//to run others jobs

try {
errorCode = null;tDBRow_1Process(globalMap);
if(!"failure".equals(status)) { status = "end"; }
}catch (TalendException e_tDBRow_1) {
globalMap.put("tDBRow_1_SUBPROCESS_STATE", -1);

e_tDBRow_1.printStackTrace();

}

this.globalResumeTicket = true;//to run tPostJob




        end = System.currentTimeMillis();

        if (watch) {
            System.out.println((end-startTime)+" milliseconds");
        }

        endUsedMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
        if (false) {
            System.out.println((endUsedMemory - startUsedMemory) + " bytes memory increase when running : J2_f_detection");
        }



if (execStat) {
    runStat.updateStatOnJob(RunStat.JOBEND, fatherNode);
    runStat.stopThreadStat();
}
    int returnCode = 0;


    if(errorCode == null) {
         returnCode = status != null && status.equals("failure") ? 1 : 0;
    } else {
         returnCode = errorCode.intValue();
    }
    resumeUtil.addLog("JOB_ENDED", "JOB:" + jobName, parent_part_launcher, Thread.currentThread().getId() + "", "","" + returnCode,"","","");

    return returnCode;

  }

    // only for OSGi env
    public void destroy() {


    }














    private java.util.Map<String, Object> getSharedConnections4REST() {
        java.util.Map<String, Object> connections = new java.util.HashMap<String, Object>();






        return connections;
    }

    private void evalParam(String arg) {
        if (arg.startsWith("--resuming_logs_dir_path")) {
            resuming_logs_dir_path = arg.substring(25);
        } else if (arg.startsWith("--resuming_checkpoint_path")) {
            resuming_checkpoint_path = arg.substring(27);
        } else if (arg.startsWith("--parent_part_launcher")) {
            parent_part_launcher = arg.substring(23);
        } else if (arg.startsWith("--watch")) {
            watch = true;
        } else if (arg.startsWith("--stat_port=")) {
            String portStatsStr = arg.substring(12);
            if (portStatsStr != null && !portStatsStr.equals("null")) {
                portStats = Integer.parseInt(portStatsStr);
            }
        } else if (arg.startsWith("--trace_port=")) {
            portTraces = Integer.parseInt(arg.substring(13));
        } else if (arg.startsWith("--client_host=")) {
            clientHost = arg.substring(14);
        } else if (arg.startsWith("--context=")) {
            contextStr = arg.substring(10);
            isDefaultContext = false;
        } else if (arg.startsWith("--father_pid=")) {
            fatherPid = arg.substring(13);
        } else if (arg.startsWith("--root_pid=")) {
            rootPid = arg.substring(11);
        } else if (arg.startsWith("--father_node=")) {
            fatherNode = arg.substring(14);
        } else if (arg.startsWith("--pid=")) {
            pid = arg.substring(6);
        } else if (arg.startsWith("--context_type")) {
            String keyValue = arg.substring(15);
			int index = -1;
            if (keyValue != null && (index = keyValue.indexOf('=')) > -1) {
                if (fatherPid==null) {
                    context_param.setContextType(keyValue.substring(0, index), replaceEscapeChars(keyValue.substring(index + 1)));
                } else { // the subjob won't escape the especial chars
                    context_param.setContextType(keyValue.substring(0, index), keyValue.substring(index + 1) );
                }

            }

		} else if (arg.startsWith("--context_param")) {
            String keyValue = arg.substring(16);
            int index = -1;
            if (keyValue != null && (index = keyValue.indexOf('=')) > -1) {
                if (fatherPid==null) {
                    context_param.put(keyValue.substring(0, index), replaceEscapeChars(keyValue.substring(index + 1)));
                } else { // the subjob won't escape the especial chars
                    context_param.put(keyValue.substring(0, index), keyValue.substring(index + 1) );
                }
            }
        } else if (arg.startsWith("--log4jLevel=")) {
            log4jLevel = arg.substring(13);
		} else if (arg.startsWith("--audit.enabled") && arg.contains("=")) {//for trunjob call
		    final int equal = arg.indexOf('=');
			final String key = arg.substring("--".length(), equal);
			System.setProperty(key, arg.substring(equal + 1));
		}
    }
    
    private static final String NULL_VALUE_EXPRESSION_IN_COMMAND_STRING_FOR_CHILD_JOB_ONLY = "<TALEND_NULL>";

    private final String[][] escapeChars = {
        {"\\\\","\\"},{"\\n","\n"},{"\\'","\'"},{"\\r","\r"},
        {"\\f","\f"},{"\\b","\b"},{"\\t","\t"}
        };
    private String replaceEscapeChars (String keyValue) {

		if (keyValue == null || ("").equals(keyValue.trim())) {
			return keyValue;
		}

		StringBuilder result = new StringBuilder();
		int currIndex = 0;
		while (currIndex < keyValue.length()) {
			int index = -1;
			// judege if the left string includes escape chars
			for (String[] strArray : escapeChars) {
				index = keyValue.indexOf(strArray[0],currIndex);
				if (index>=0) {

					result.append(keyValue.substring(currIndex, index + strArray[0].length()).replace(strArray[0], strArray[1]));
					currIndex = index + strArray[0].length();
					break;
				}
			}
			// if the left string doesn't include escape chars, append the left into the result
			if (index < 0) {
				result.append(keyValue.substring(currIndex));
				currIndex = currIndex + keyValue.length();
			}
		}

		return result.toString();
    }

    public Integer getErrorCode() {
        return errorCode;
    }


    public String getStatus() {
        return status;
    }

    ResumeUtil resumeUtil = null;
}
/************************************************************************************************
 *     348069 characters generated by Talend Open Studio for Data Integration 
 *     on the 3 décembre 2026 à 00:44:29 WAT
 ************************************************************************************************/